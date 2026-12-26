# Architecture & Technical Design: Cloud-Based PDF Converter

This document details the architectural design, security model, data flow, and serverless component implementation for **Project 02: Cloud-Based PDF Document Converter**.

---

## 1. System Architecture Diagram

```mermaid
flowchart TD
    subgraph Client["Frontend Client (Browser)"]
        UI["Web UI: HTML5 + CSS3 + Vanilla JS"]
        FR["FileReader API (.txt parsing)"]
        Fetch["Fetch API (POST /convert)"]
        DL["Download Trigger (Presigned URL)"]
    end

    subgraph AWSCloud["Amazon Web Services (ap-southeast-2)"]
        subgraph S3Web["Amazon S3 Static Hosting"]
            StaticAssets["Frontend Assets (index.html, style.css, app.js, config.js)"]
        end

        subgraph APIGW["Amazon API Gateway (HTTP API v2)"]
            Route["Route: POST /convert"]
            CORS["CORS Preflight & Headers"]
        end

        subgraph Compute["AWS Lambda (Python 3.12)"]
            Handler["lambda_handler"]
            Sanitizer["Text & Unicode Sanitizer"]
            PDFGen["fpdf Engine (In-Memory PDF Generation)"]
            S3Upload["boto3 S3 Client (PutObject)"]
            Signer["S3 Presigned URL Signer"]
        end

        subgraph Security["AWS Identity & Access Management (IAM)"]
            Role["pdf-converter-lambda-role"]
            Policy["Least-Privilege Policy (s3:PutObject, s3:GetObject)"]
        end

        subgraph S3Storage["Amazon S3 Temporary Storage"]
            PDFObjects["generated-pdfs/{uuid}/{filename}.pdf"]
            Lifecycle["1-Day Expiration Lifecycle Rule"]
        end
    end

    UI -->|Loads from| StaticAssets
    FR -->|Populates| UI
    UI -->|Submits text & filename| Fetch
    Fetch -->|HTTP POST Request| CORS
    CORS --> Route
    Route -->|AWS_PROXY Integration| Handler
    Handler --> Sanitizer
    Sanitizer --> PDFGen
    PDFGen --> S3Upload
    Role -.->|Authorizes| S3Upload
    Policy -.->|Restricts to pdf-storage-*| Role
    S3Upload -->|Writes PDF| PDFObjects
    Handler --> Signer
    Signer -->|Creates 1-hour signed URL| Handler
    Handler -->|HTTP 200 JSON Response| Route
    Route -->|Returns downloadUrl| Fetch
    Fetch -->|Updates UI| DL
    DL -->|Direct Secure Download| PDFObjects
    Lifecycle -.->|Auto-deletes after 24 hrs| PDFObjects
```

---

## 2. Component Design & Responsibilities

### 2.1 Frontend Client (Browser)
- **Zero Heavy Frameworks:** Pure HTML5, modern CSS, and Vanilla JavaScript.
- **Client-Side Text Extraction:** The HTML5 `FileReader` API reads `.txt` files directly in the browser memory, populating the input textarea before network transmission.
- **Real-Time Validation:** Verifies that text content is non-empty before dispatching HTTP calls, preventing unnecessary Lambda invocations.
- **Decoupled Configuration:** Uses `window.APP_CONFIG.API_ENDPOINT` in `config.js` to ensure environmental portability without rebuilding code.

### 2.2 Amazon S3 - Static Website Hosting
- **Bucket Name:** `pdf-web-<suffix>`
- **Hosting Mode:** Static Website Hosting (`index.html`).
- **Access Policy:** Public read permission scoped strictly to `s3:GetObject` on `arn:aws:s3:::pdf-web-<suffix>/*`.
- **Purpose:** Delivers static frontend assets with minimal cost and zero server management.

### 2.3 Amazon API Gateway - HTTP API (v2)
- **API ID:** `<api-id>`
- **Protocol:** HTTP API (Payload Format 2.0).
- **CORS Handling:**
  - Allowed Origins: `*`
  - Allowed Methods: `POST, OPTIONS`
  - Allowed Headers: `Content-Type, Authorization, X-Requested-With`
- **Route:** `POST /convert` targeting Lambda integration via `AWS_PROXY`.
- **Why HTTP API over REST API:** HTTP APIs are natively optimized for serverless applications, offering lower latency, reduced cost, and simplified configuration compared to traditional REST APIs.

### 2.4 AWS Lambda - PDF Generation Engine
- **Function Name:** `pdf-converter-function`
- **Runtime:** `python3.12`
- **Memory Allocation:** 256 MB (optimal balance between CPU performance and cost).
- **Timeout:** 15 seconds.
- **Libraries Used:** `fpdf` (version 1.7.2), `boto3`.
- **In-Memory Generation:** PDF bytes are generated in memory and streamed directly to S3 via `boto3.client('s3').put_object()`, avoiding disk I/O.
- **Normalization:** Converts multi-byte Unicode typography (such as curly quotes `“”`, apostrophes `‘’`, and em dashes `—`) to Latin-1 ASCII equivalents to ensure standard PDF rendering without missing-glyph errors.

### 2.5 Amazon S3 - PDF Storage & Lifecycle Management
- **Bucket Name:** `pdf-storage-<suffix>`
- **Security:** Private bucket. Public access is disabled (`BlockPublicAcls`, `IgnorePublicAcls`, `BlockPublicPolicy`, `RestrictPublicBuckets` set to True).
- **Partitioning:** Objects are stored under `generated-pdfs/{uuid}/{filename}.pdf` to avoid object namespace collisions.
- **Temporary Lifecycle Rule:** An S3 lifecycle policy automatically deletes objects under `generated-pdfs/` after **1 day** (24 hours), guaranteeing compliance with the temporary storage limitation.

### 2.6 AWS IAM - Least-Privilege Role
- **Role Name:** `pdf-converter-lambda-role`
- **Trust Entity:** `lambda.amazonaws.com`
- **Attached Policies:**
  1. `AWSLambdaBasicExecutionRole`: Grants permissions to create CloudWatch log streams and write logs.
  2. `pdf-converter-s3-access` (Inline Policy):
     ```json
     {
       "Version": "2012-10-17",
       "Statement": [
         {
           "Sid": "AllowS3PDFStorageAccess",
           "Effect": "Allow",
           "Action": [
             "s3:PutObject",
             "s3:GetObject"
           ],
           "Resource": "arn:aws:s3:::pdf-storage-<suffix>/*"
         }
       ]
     }
     ```

---

## 3. End-to-End Data & Execution Flow

```
[User Browser]
      │
      │ 1. User inputs text or selects .txt file
      │
      ▼
[API Gateway: POST /convert]
      │
      │ 2. Routes payload: {"text": "...", "filename": "doc"}
      │
      ▼
[AWS Lambda: lambda_handler]
      │
      │ 3. Validates text is non-empty & within size limits
      │ 4. Normalizes unicode characters
      │ 5. Generates PDF via fpdf engine (in-memory)
      │ 6. Uploads raw PDF bytes to S3: generated-pdfs/{uuid}/doc.pdf
      │ 7. Calls s3_client.generate_presigned_url('get_object', ExpiresIn=3600)
      │
      ▼
[API Gateway Response]
      │
      │ 8. Returns HTTP 200 with JSON:
      │    {"success": true, "downloadUrl": "https://...", "filename": "doc.pdf"}
      │
      ▼
[User Browser]
      │
      │ 9. Displays success card with "Download PDF" button
      │ 10. User clicks button to securely download PDF directly from S3
```

---

## 4. Security & Compliance Highlights

| Design Aspect | Implementation | Justification |
| :--- | :--- | :--- |
| **S3 Access Control** | Private bucket + S3 Pre-signed URLs | Ensures user-generated files are never publicly enumerable or accessible without authorization. |
| **IAM Permissions** | Resource-scoped inline policy | The Lambda function can only access its designated storage bucket, preventing lateral privilege escalation. |
| **Data Retention** | S3 Lifecycle rule (1 day) | Prevents accumulating stale files and guarantees temporary storage limitations. |
| **Input Validation** | Character limit & sanitization | Enforces a maximum text limit (500,000 characters) to mitigate denial-of-service or memory exhaustion. |
| **CORS Policy** | Restricted headers & methods | Permits cross-origin POST conversion and OPTIONS preflight while maintaining controlled API access. |

---

## 5. Cost & Free Tier Analysis

Under the AWS Free Tier, running this architecture incurs **$0.00** during development and testing:
- **AWS Lambda:** 1,000,000 free requests per month and 400,000 GB-seconds of compute time.
- **Amazon API Gateway:** 1,000,000 free HTTP API calls per month for the first 12 months.
- **Amazon S3:** 5 GB of standard storage and 20,000 GET requests per month.

