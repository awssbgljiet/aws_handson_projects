> ← [All Projects](../../README.md) / [Vrund Jotania](../README.md) / **PDF Document Converter**

# Cloud-Based PDF Document Converter

> **Live Demo:** http://pdf-web-e0aa45e9.s3-website-ap-southeast-2.amazonaws.com *(Author's deployed copy — follow the guide below to build your own.)*

![Cloud PDF Document Converter](screenshots/01-web-app.png)

A simple, beginner-friendly serverless web application where users enter text or upload a `.txt` file and convert it into a downloadable PDF using **Amazon S3, Amazon API Gateway (HTTP API), AWS Lambda (Python), and AWS IAM**.

> **Level:** Beginner  |  **Cost:** Free Tier / ~\$0 for workshop use  |  **Time:** ~30–40 minutes

---

## Scope

- No login / no Cognito
- No database / no DynamoDB
- Generated PDFs are stored in a **private S3 bucket** and downloaded via **1-hour pre-signed URLs**
- PDFs **auto-delete after 1 day** via an S3 Lifecycle rule

---

## Architecture Overview

```text
User Browser (HTML / CSS / Vanilla JS)
   │
   ├── 1. Loads web UI ─────────────► S3 Bucket (Static Website Hosting)
   │
   ├── 2. POST /convert (JSON) ─────► API Gateway (HTTP API v2)
   │                                       │
   │                                       ▼
   │                                  AWS Lambda (Python 3.12 + fpdf)
   │                                  - generates PDF in memory
   │                                  - uploads to private S3 bucket
   │                                  - returns 1-hour pre-signed URL
   │                                       │
   │                                       ▼
   └── 3. Downloads PDF ◄──────────── S3 Bucket (Private Storage, 1-day expiry)
```

| Service | Role in this project |
|---|---|
| **Amazon S3 (2 buckets)** | One public bucket hosts the website; one **private** bucket stores temporary PDFs for 1 day |
| **Amazon API Gateway (HTTP API)** | Public HTTPS endpoint `POST /convert` with CORS |
| **AWS Lambda (Python 3.12)** | Runs `lambda_function.py` + `fpdf` (packaged inside `backend/lambda_deployment.zip`) |
| **AWS IAM** | Gives Lambda least-privilege access to write/read only the PDF storage bucket |
| **Amazon CloudWatch** | Stores Lambda logs |

---

## Project Structure

```text
PDF-Converter/
├── frontend/
│   ├── index.html              # Web UI (text input + .txt drag-and-drop)
│   ├── style.css               # Minimalist styling
│   ├── app.js                  # Calls POST /convert and shows download link
│   └── config.js               # Set your API_ENDPOINT URL here
├── backend/
│   ├── lambda_function.py      # Python Lambda handler
│   ├── requirements.txt        # fpdf==1.7.2
│   ├── build_package.py        # Rebuilds lambda_deployment.zip if you edit code
│   └── lambda_deployment.zip   # Ready-to-upload Lambda zip package (~136 KB)
├── deploy/
│   ├── deploy.py               # Optional automated AWS deployment script
│   ├── deploy.ps1              # Optional PowerShell wrapper
│   └── teardown.py             # Optional automated cleanup script
├── ARCHITECTURE.md             # Extra technical design notes
└── README.md                   # This guide
```

---

## Prerequisites

- An AWS account with a billing alert enabled (**Billing and Cost Management → Budgets → Zero spend budget**)
- Pick **one AWS Region** (for example `ap-south-1` Mumbai) and stay in it for every step below *(IAM is global)*
- *(Optional)* Python 3.10+ and AWS CLI only if you want to use the automated script in Option B

---

## My Values (Keep Handy as You Go)

| Value | Example | Your Value |
|---|---|---|
| **AWS Region** | `ap-south-1` | |
| **Storage Bucket Name** *(private)* | `pdf-storage-yourname-2026` | |
| **Website Bucket Name** *(public)* | `pdf-web-yourname-2026` | |
| **S3 Website URL** | `http://<web-bucket>.s3-website.<region>.amazonaws.com` | |
| **API Invoke URL** | `https://<api-id>.execute-api.<region>.amazonaws.com` | |
| **Full Convert Endpoint** | `https://<api-id>.execute-api.<region>.amazonaws.com/convert` | |

---

## Option A: Step-by-Step Guide (AWS Console — Recommended)

Follow the steps **in order**. No screenshots or local tools needed.

### Step 1: Create the Private PDF Storage Bucket (+ 1-Day Auto-Delete)

1. Open **S3** → click **Create bucket**.
2. **Bucket name:** globally unique, e.g. `pdf-storage-yourname-2026`.
3. **AWS Region:** your chosen region (e.g. `ap-south-1`).
4. Keep **Block all public access** **ON** (default). This bucket stays **private**.
5. Click **Create bucket**.
6. **Add the 1-day auto-delete rule:**
   - Open your storage bucket → go to the **Management** tab.
   - Under **Lifecycle rules**, click **Create lifecycle rule**.
   - **Lifecycle rule name:** `ExpireTemporaryPDFsAfter1Day`.
   - Under **Choose a rule scope**, select **Limit the scope of this rule using one or more filters**.
   - **Prefix:** `generated-pdfs/`
   - Under **Lifecycle rule actions**, tick **Expire current versions of objects**.
   - **Days after object creation:** `1`.
   - Click **Create rule**.

---

### Step 2: Create the Public Frontend Website Bucket

Creating this bucket before API Gateway lets you paste the exact website URL into CORS once.

1. Open **S3** → click **Create bucket**.
2. **Bucket name:** globally unique, e.g. `pdf-web-yourname-2026`.
3. **AWS Region:** same region as Step 1.
4. Under **Block Public Access settings**, **untick** *"Block all public access"* and tick the warning acknowledgement box.
5. Click **Create bucket**.
6. Open this bucket → **Properties** tab → scroll to **Static website hosting** → click **Edit**.
7. Select **Enable**, set **Index document** to `index.html`, and click **Save changes**.
8. Copy the **Bucket website endpoint** (starts with `http://`) into your **My Values** table.
9. Go to **Permissions** tab → **Bucket policy** → click **Edit**, paste the JSON below, replace `<YOUR_WEB_BUCKET_NAME>`, and click **Save changes**:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicReadGetObject",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::<YOUR_WEB_BUCKET_NAME>/*"
    }
  ]
}
```

---

### Step 3: Create the IAM Role for Lambda

1. Open **IAM** → left menu **Roles** → **Create role**.
2. **Trusted entity type:** **AWS service** → **Use case:** **Lambda** → click **Next**.
3. Search for and tick **`AWSLambdaBasicExecutionRole`** (allows CloudWatch Logs) → click **Next**.
4. **Role name:** `pdf-converter-lambda-role` → click **Create role**.
5. Open the newly created role `pdf-converter-lambda-role`.
6. Click **Add permissions** → **Create inline policy** → switch to the **JSON** tab.
7. Paste the JSON below and replace `<YOUR_STORAGE_BUCKET_NAME>` with the **private storage bucket** name from Step 1:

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
      "Resource": "arn:aws:s3:::<YOUR_STORAGE_BUCKET_NAME>/*"
    }
  ]
}
```

8. Click **Next**, name the policy `pdf-converter-s3-access`, and click **Create policy**.

---

### Step 4: Create the Lambda Function (Upload the `.zip` Package)

Because `fpdf` is a third-party Python library, you **must** upload `backend/lambda_deployment.zip` rather than pasting `lambda_function.py` alone.

1. Open **Lambda** (same region) → click **Create function**.
2. Select **Author from scratch**.
3. **Function name:** `pdf-converter-function`.
4. **Runtime:** **Python 3.12**.
5. **Architecture:** `x86_64`.
6. Expand **Change default execution role** → select **Use an existing role** → pick `pdf-converter-lambda-role`.
7. Click **Create function**.
8. **Upload the zip file:**
   - In the **Code** tab, on the right side of **Code source**, click **Upload from** → **.zip file**.
   - Click **Upload** and choose [`backend/lambda_deployment.zip`](backend/lambda_deployment.zip) from this folder → click **Save**.
9. **Check the Handler:**
   - Scroll down on the **Code** tab to **Runtime settings** → confirm **Handler** is `lambda_function.lambda_handler` (if not, click **Edit** and update it).
10. **Set Memory & Timeout:**
    - Go to **Configuration** → **General configuration** → click **Edit**.
    - **Memory:** `256 MB`.
    - **Timeout:** `0 min 15 sec`.
    - Click **Save**.
11. **Add Environment Variables:**
    - Go to **Configuration** → **Environment variables** → click **Edit** → **Add environment variable**.
    - Add both:

    | Key | Value |
    |---|---|
    | `PDF_STORAGE_BUCKET` | Your **private storage bucket** name from Step 1 |
    | `URL_EXPIRATION_SECONDS` | `3600` *(1 hour)* |

    - Click **Save**.

---

### Step 5: Create the API Gateway (HTTP API)

1. Open **API Gateway** (same region) → click **Create API**.
2. Find **HTTP API** and click **Build**.
3. Click **Add integration** → select **Lambda** → choose `pdf-converter-function`.
4. **API name:** `pdf-converter-api` → click **Next**.
5. **Configure routes:**
   - **Method:** `POST`
   - **Resource path:** `/convert`
   - Confirm **Integration target** is `pdf-converter-function`.
   - Click **Next**.
6. **Configure stages:** keep `$default` with **Auto-deploy** enabled → click **Next** → click **Create**.
7. Copy the **Invoke URL** from the API details page (e.g. `https://abc123.execute-api.ap-south-1.amazonaws.com`).
   Your full endpoint is that URL **plus `/convert`**.
8. **Configure CORS:**
   - In the left menu, click **Develop** → **CORS** (or **CORS**) → click **Configure**.
   - **Access-Control-Allow-Origin:** paste your **S3 Website URL** from Step 2 (no trailing `/`) → click **Add**. *(For quick testing you can use `*` instead.)*
   - **Access-Control-Allow-Methods:** add `POST` and `OPTIONS`.
   - **Access-Control-Allow-Headers:** type `content-type` → click **Add**.
   - **Access-Control-Max-Age:** `3600`.
   - Click **Save**.

---

### Step 6: Update `config.js` & Upload the Frontend to S3

1. Open [`frontend/config.js`](frontend/config.js) in a text editor and replace the URL with **your** full endpoint (including `/convert`):
   ```javascript
   window.APP_CONFIG = {
     API_ENDPOINT: "https://YOUR-API-ID.execute-api.ap-south-1.amazonaws.com/convert"
   };
   ```
2. Save the file.
3. Open your **website bucket** (`pdf-web-...`) → **Objects** tab → click **Upload**.
4. Click **Add files** and select **`index.html`**, **`style.css`**, **`app.js`**, and **`config.js`** from the `frontend/` folder *(the 4 files directly, **not** the folder itself)*.
5. Click **Upload** → wait for all 4 files to succeed → click **Close**.
6. Open your **S3 Website URL** from Step 2 in your browser.

---

## Testing (Inside-Out)

### Test 1: Lambda Alone
1. Open `pdf-converter-function` → **Test** tab → create an event named `pdf-test` with:
   ```json
   {
     "text": "Hello AWS Serverless!\nThis is a test PDF.",
     "filename": "test_doc"
   }
   ```
2. Click **Test**.
3. **Expected:** `statusCode: 200` and a JSON `body` containing `"success": true` and a `downloadUrl`.
4. Check your **private storage bucket** in S3: a PDF now exists under `generated-pdfs/`.

### Test 2: API Gateway Endpoint
**AWS CloudShell / Mac / Linux:**
```bash
curl -X POST "https://YOUR-API-ID.execute-api.ap-south-1.amazonaws.com/convert" \
  -H "Content-Type: application/json" \
  -d '{"text":"Hello from API test!","filename":"api_sample"}'
```

**Windows PowerShell:**
```powershell
Invoke-RestMethod -Method Post `
  -Uri "https://YOUR-API-ID.execute-api.ap-south-1.amazonaws.com/convert" `
  -ContentType "application/json" `
  -Body '{"text":"Hello from PowerShell!","filename":"ps_sample"}'
```

**Expected:** JSON response with `"success": true`, `"filename"`, `"sizeKb"`, and `"downloadUrl"`.

### Test 3: Full Browser App
1. Open your S3 Website URL.
2. Type text (or drag-and-drop a `.txt` file).
3. Enter a filename and click **Convert to PDF**.
4. Click **Download PDF** and verify the file opens properly!

---

## Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| `No module named 'fpdf'` in Lambda | Code was pasted instead of uploading the `.zip` | Re-upload `backend/lambda_deployment.zip` via **Upload from → .zip file** |
| `500 PDF_STORAGE_BUCKET is missing` | Environment variable not set | Add `PDF_STORAGE_BUCKET` in Lambda → **Configuration → Environment variables** |
| Browser console shows **CORS error** | Missing or wrong origin in API Gateway CORS | Check API Gateway → **CORS**: exact S3 website URL (no trailing `/`), methods `POST, OPTIONS`, header `content-type`, and click **Save** |
| `404 Not Found` when converting | `API_ENDPOINT` is missing `/convert` | Ensure `frontend/config.js` ends with `/convert` |
| `403 Forbidden` when opening website | Website bucket policy or Block Public Access misconfigured | Untick Block Public Access on `pdf-web-...`, verify bucket policy name, and ensure files aren't inside a subfolder |
| `AccessDenied` when downloading PDF or uploading | IAM policy points to wrong bucket | Ensure `pdf-converter-s3-access` points to `arn:aws:s3:::<YOUR_STORAGE_BUCKET_NAME>/*` |
| `AccessDenied` when opening S3 object URL directly | Expected! | The storage bucket is **private**. Only the 1-hour **pre-signed link** returned by Lambda works |
| Changes to `lambda_function.py` didn't take effect | Zip was not rebuilt | Run `python backend/build_package.py` and re-upload `lambda_deployment.zip` |

---

## Cleanup (Avoid Charges)

1. **S3 (both buckets):** open each bucket → **Empty** → **Delete**.
2. **API Gateway:** delete `pdf-converter-api`.
3. **Lambda:** delete `pdf-converter-function`.
4. **CloudWatch:** delete log group `/aws/lambda/pdf-converter-function`.
5. **IAM:** delete role `pdf-converter-lambda-role`.

---

## Option B: Automated CLI Deployment (Optional)

If you prefer automation and already have AWS CLI + Python configured (`pip install boto3`):

```bash
# Deploy everything and run a live verification test
python deploy/deploy.py

# Tear down all resources when done
python deploy/teardown.py
```

*(On Windows PowerShell you can also run `.\deploy\deploy.ps1`.)*
