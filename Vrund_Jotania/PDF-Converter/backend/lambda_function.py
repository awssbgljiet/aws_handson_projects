"""
AWS Lambda Function: Plain Text to PDF Document Converter
Converts raw text or uploaded .txt file content into a downloadable PDF,
saves it to Amazon S3, and returns a secure pre-signed download link.
"""

import json
import os
import re
import uuid
import base64
import logging
import unicodedata
from datetime import datetime
import boto3
from botocore.exceptions import ClientError
from fpdf import FPDF

# Configure structured logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# S3 Client & Configuration
S3_CLIENT = boto3.client("s3")
PDF_STORAGE_BUCKET = os.environ.get("PDF_STORAGE_BUCKET")
URL_EXPIRATION_SECONDS = int(os.environ.get("URL_EXPIRATION_SECONDS", "3600"))

# Maximum permitted text size (approx 500 KB / ~100 pages of plain text)
MAX_TEXT_LENGTH = 500_000

# CORS headers for all responses
CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Authorization, X-Requested-With",
    "Content-Type": "application/json"
}


class DocumentPDF(FPDF):
    """Custom PDF class with clean header and footer styling."""

    def __init__(self, doc_title="Converted Document", *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.doc_title = doc_title

    def header(self):
        # Top banner with title and divider line
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(100, 116, 139) # slate gray
        self.cell(0, 7, self.doc_title, 0, 1, "L")
        
        # Subtle horizontal rule
        self.set_draw_color(226, 232, 240)
        self.set_line_width(0.3)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(5)

    def footer(self):
        # Bottom footer with page numbers
        self.set_y(-15)
        self.set_font("Helvetica", "I", 9)
        self.set_text_color(148, 163, 184)
        
        # Footer rule
        self.set_draw_color(226, 232, 240)
        self.set_line_width(0.2)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(2)

        page_info = f"Page {self.page_no()} of {{nb}}"
        self.cell(0, 10, page_info, 0, 0, "C")


def sanitize_text(text: str) -> str:
    """
    Normalizes unicode punctuation, quotes, dashes, and whitespace
    to ensure seamless rendering in standard PDF Helvetica font.
    """
    replacements = {
        "\u201c": '"', "\u201d": '"',   # Smart double quotes
        "\u2018": "'", "\u2019": "'",   # Smart single quotes
        "\u2014": " - ", "\u2013": "-", # Em and En dashes
        "\u2026": "...",                # Ellipsis
        "\u2022": "* ",                 # Bullet point
        "\u00a0": " ",                  # Non-breaking space
        "\t": "    ",                    # Tabs to 4 spaces
        "\r\n": "\n", "\r": "\n"        # Normalize line endings
    }
    for old, new in replacements.items():
        text = text.replace(old, new)

    # Normalize remaining Unicode and convert safely to Latin-1
    normalized = unicodedata.normalize("NFKD", text)
    return normalized.encode("latin-1", "replace").decode("latin-1")


def sanitize_filename(filename: str) -> str:
    """Ensures safe, clean alphanumeric filename without path traversal."""
    if not filename:
        return "document"
    # Remove file extension if present
    base = filename.rsplit(".", 1)[0]
    # Replace non-alphanumeric chars with hyphen
    cleaned = re.sub(r"[^a-zA-Z0-9_\- ]", "", base).strip()
    return cleaned[:50] if cleaned else "document"


def build_response(status_code: int, body: dict) -> dict:
    """Helper to return API Gateway-compatible response with CORS headers."""
    return {
        "statusCode": status_code,
        "headers": CORS_HEADERS,
        "body": json.dumps(body)
    }


def lambda_handler(event, context):
    """
    Main Lambda entry point.
    Handles HTTP API POST /convert requests or direct test invocations.
    """
    logger.info("Received event: %s", json.dumps(event, default=str))

    # 1. Handle HTTP preflight CORS (OPTIONS)
    http_method = (
        event.get("requestContext", {}).get("http", {}).get("method")
        or event.get("httpMethod")
    )
    if http_method == "OPTIONS":
        return build_response(200, {"message": "CORS preflight OK"})

    # Check S3 bucket configuration
    if not PDF_STORAGE_BUCKET:
        logger.error("Environment variable PDF_STORAGE_BUCKET is not set.")
        return build_response(500, {"error": "Server configuration error: PDF_STORAGE_BUCKET is missing."})

    # 2. Extract and parse request body
    try:
        body = event.get("body")
        if not body:
            # Fallback for direct testing invocation
            body = event

        if isinstance(body, str):
            # Check for base64 encoding from API Gateway
            if event.get("isBase64Encoded"):
                body = base64.b64decode(body).decode("utf-8", errors="replace")
            body = json.loads(body)
    except Exception as parse_err:
        logger.warning("Failed to parse request JSON: %s", str(parse_err))
        return build_response(400, {"error": "Invalid request: body must be valid JSON."})

    # 3. Validate text input
    raw_text = body.get("text", "")
    if not isinstance(raw_text, str) or not raw_text.strip():
        return build_response(400, {"error": "Please provide non-empty text to convert."})

    if len(raw_text) > MAX_TEXT_LENGTH:
        return build_response(413, {
            "error": f"Text size exceeds maximum allowed limit ({MAX_TEXT_LENGTH:,} characters)."
        })

    # 4. Extract options
    raw_filename = body.get("filename", "converted_document")
    clean_name = sanitize_filename(raw_filename)
    final_pdf_name = f"{clean_name}.pdf"
    cleaned_text = sanitize_text(raw_text)

    # 5. Generate PDF
    try:
        pdf = DocumentPDF(doc_title=f"{clean_name} - PDF Document")
        pdf.alias_nb_pages()
        pdf.set_auto_page_break(auto=True, margin=20)
        pdf.set_margins(20, 20, 20)
        pdf.add_page()

        # Document Header Banner in PDF body
        pdf.set_font("Helvetica", "B", 18)
        pdf.set_text_color(15, 23, 42) # slate 900
        pdf.cell(0, 10, clean_name.replace("_", " ").title(), 0, 1, "L")

        # Timestamp & Meta
        generation_time = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
        pdf.set_font("Helvetica", "I", 9)
        pdf.set_text_color(100, 116, 139) # slate 500
        pdf.cell(0, 6, f"Generated on {generation_time} | Serverless PDF Converter", 0, 1, "L")
        pdf.ln(4)

        # Body Text
        pdf.set_font("Helvetica", "", 11)
        pdf.set_text_color(30, 41, 59) # slate 800
        # Line height 7mm provides comfortable reading
        pdf.multi_cell(0, 7, cleaned_text)

        raw_output = pdf.output(dest="S")
        pdf_bytes = raw_output.encode("latin1") if isinstance(raw_output, str) else bytes(raw_output)
        pdf_size_kb = round(len(pdf_bytes) / 1024, 2)
        logger.info("PDF generated successfully. Size: %s KB", pdf_size_kb)

    except Exception as pdf_err:
        logger.exception("PDF generation error: %s", str(pdf_err))
        return build_response(500, {"error": f"Failed to generate PDF: {str(pdf_err)}"})

    # 6. Upload PDF to S3
    file_id = uuid.uuid4().hex[:12]
    s3_key = f"generated-pdfs/{file_id}/{final_pdf_name}"

    try:
        S3_CLIENT.put_object(
            Bucket=PDF_STORAGE_BUCKET,
            Key=s3_key,
            Body=pdf_bytes,
            ContentType="application/pdf",
            ContentDisposition=f'attachment; filename="{final_pdf_name}"'
        )
        logger.info("Uploaded PDF to s3://%s/%s", PDF_STORAGE_BUCKET, s3_key)
    except ClientError as s3_upload_err:
        logger.exception("S3 PutObject error: %s", str(s3_upload_err))
        return build_response(500, {"error": "Failed to store PDF document in cloud storage."})

    # 7. Generate Pre-signed Download URL
    try:
        presigned_url = S3_CLIENT.generate_presigned_url(
            "get_object",
            Params={
                "Bucket": PDF_STORAGE_BUCKET,
                "Key": s3_key,
                "ResponseContentType": "application/pdf",
                "ResponseContentDisposition": f'attachment; filename="{final_pdf_name}"'
            },
            ExpiresIn=URL_EXPIRATION_SECONDS
        )
    except ClientError as presign_err:
        logger.exception("S3 Pre-sign error: %s", str(presign_err))
        return build_response(500, {"error": "Failed to create secure download link."})

    # 8. Return success response
    return build_response(200, {
        "success": True,
        "message": "PDF converted successfully!",
        "filename": final_pdf_name,
        "sizeKb": pdf_size_kb,
        "downloadUrl": presigned_url,
        "expiresInSeconds": URL_EXPIRATION_SECONDS
    })
