> ← [All Projects](../../README.md) / [Vrund Jotania](../README.md) / **Website Uptime Monitor**

# Serverless Website Uptime Monitor

> **Live Demo:** http://uptime-monitor-134911380977-syd.s3-website-ap-southeast-2.amazonaws.com *(Author's deployed copy — follow the guide below to build your own.)*

A simple, beginner-friendly Website Uptime Monitor built using **HTML, CSS, Vanilla JavaScript, and AWS Serverless services**. It checks websites automatically every 5 minutes, displays live status on a dashboard, and sends an email alert when a site goes down.

> **Level:** Beginner  |  **Cost:** Free Tier / ~\$0 for workshop use  |  **Time:** ~30–40 minutes

---

## Architecture & AWS Services

```text
                       ┌──────────────────────────┐
                       │  EventBridge Scheduler   │
                       │    (Every 5 Minutes)     │
                       └────────────┬─────────────┘
                                    │ triggers
                                    ▼
┌──────────────┐  "Check Now"  ┌──────────────┐  saves      ┌──────────────────┐
│   Browser    │ ────────────► │  AWS Lambda  │ ──────────► │    Amazon S3     │
│  Dashboard   │ ◄──────────── │  (Node.js)   │ status.json │ (Static Website  │
└──────────────┘ fetches JSON  └──────┬───────┘             │  + status.json)  │
       ▲                              │ if a site is down   └────────┬─────────┘
       │                              ▼                              │ serves
       └──────────────────────── Amazon SNS ─────────────────────────┘
                                (Email Alert)
```

| Service | Role in this project |
|---|---|
| **Amazon S3** | Hosts the static dashboard (`index.html`, `style.css`, `app.js`) and stores `status.json` |
| **AWS Lambda** | Runs `lambda/index.mjs` to check the predefined websites, save `status.json`, and alert SNS |
| **Lambda Function URL** | Gives the **"Check Now"** button a direct HTTPS endpoint to trigger Lambda |
| **Amazon EventBridge Scheduler** | Triggers Lambda automatically every 5 minutes |
| **Amazon SNS** | Sends an email alert when a website becomes unavailable |
| **Amazon CloudWatch** | Stores Lambda logs for debugging |
| **AWS IAM** | Gives Lambda least-privilege access to S3 and SNS |

**Websites checked by default** (defined inside `lambda/index.mjs`):
- `https://www.google.com` (expected: **Online**, HTTP 200)
- `https://httpbin.org/status/500` (expected: **Down**, HTTP 500 — tests error detection)
- `https://offline-test-website.com` (expected: **Down**, unreachable — tests network failure alert)

---

## Project Structure

```text
Website-Uptime-Monitor/
├── frontend/
│   ├── index.html     # Dashboard layout
│   ├── style.css      # Responsive styling
│   └── app.js         # Fetches status.json and handles "Check Now"
├── lambda/
│   └── index.mjs      # Node.js Lambda handler (S3 + SNS)
├── deploy.ps1         # Optional PowerShell update script (edit placeholders first)
└── README.md          # This guide
```

---

## Prerequisites

- An AWS account with a billing alert enabled (**Billing and Cost Management → Budgets → Zero spend budget**)
- Pick **one AWS Region** (for example `ap-south-1` Mumbai) and use it for every step below *(IAM is global)*
- An email address you can open (for SNS alert confirmation)

---

## My Values (Keep Handy as You Go)

| Value | Example | Your Value |
|---|---|---|
| **AWS Region** | `ap-south-1` | |
| **12-digit Account ID** | `123456789012` *(top-right account menu)* | |
| **S3 Bucket Name** | `uptime-monitor-yourname-2026` | |
| **S3 Website URL** | `http://<bucket>.s3-website.<region>.amazonaws.com` | |
| **SNS Topic ARN** | `arn:aws:sns:<region>:<account-id>:website-uptime-alerts` | |
| **Lambda Function URL** | `https://<id>.lambda-url.<region>.on.aws/` | |

---

## Step-by-Step Guide (AWS Console)

Follow the steps **in order**. No screenshots are needed.

### Step 1: Create the S3 Bucket for the Dashboard & `status.json`

1. Open **S3** → click **Create bucket**.
2. **Bucket name:** choose a globally unique name, e.g. `uptime-monitor-yourname-2026`.
3. **AWS Region:** your chosen region (e.g. `ap-south-1`).
4. Under **Block Public Access settings for this bucket**, **untick** *"Block all public access"* and tick the acknowledgement checkbox below it.
5. Click **Create bucket**.
6. Open your new bucket → go to the **Properties** tab → scroll to the bottom → **Static website hosting** → click **Edit**.
7. Select **Enable**, set **Index document** to `index.html`, and click **Save changes**.
8. Copy the **Bucket website endpoint** (starts with `http://`) into your **My Values** table.
9. Go to the **Permissions** tab → **Bucket policy** → click **Edit**, paste the JSON below, replace `<YOUR_BUCKET_NAME>`, and click **Save changes**:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicReadGetObject",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::<YOUR_BUCKET_NAME>/*"
    }
  ]
}
```

---

### Step 2: Create the SNS Topic & Confirm Your Email

1. Open **Amazon SNS** (same region) → in the left menu click **Topics** → **Create topic**.
2. **Type:** **Standard**.
3. **Name:** `website-uptime-alerts`.
4. Click **Create topic**.
5. Copy the **ARN** shown on the topic page into your **My Values** table.
6. Click **Create subscription**:
   - **Protocol:** **Email**
   - **Endpoint:** your email address
   - Click **Create subscription**.
7. Open your email inbox (**check Spam/Junk too**) and click **Confirm subscription** inside the email from AWS (*"AWS Notification - Subscription Confirmation"*).
8. Back in SNS, refresh the page and confirm the subscription status is **Confirmed**.

> **Important:** Alerts will **not** be sent until you click the confirmation link.

---

### Step 3: Create the IAM Role for Lambda

1. Open **IAM** → left menu **Roles** → **Create role**.
2. **Trusted entity type:** **AWS service** → **Use case:** **Lambda** → click **Next**.
3. Search for and tick **`AWSLambdaBasicExecutionRole`** (allows CloudWatch Logs) → click **Next**.
4. **Role name:** `website-uptime-monitor-lambda-role` → click **Create role**.
5. Open the newly created role `website-uptime-monitor-lambda-role`.
6. Under **Permissions policies**, click **Add permissions** → **Create inline policy**.
7. Switch to the **JSON** tab, paste the policy below, and replace `<YOUR_BUCKET_NAME>`, `<REGION>`, and `<YOUR_ACCOUNT_ID>`:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ReadWriteStatusJson",
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject"
      ],
      "Resource": "arn:aws:s3:::<YOUR_BUCKET_NAME>/status.json"
    },
    {
      "Sid": "PublishUptimeAlerts",
      "Effect": "Allow",
      "Action": "sns:Publish",
      "Resource": "arn:aws:sns:<REGION>:<YOUR_ACCOUNT_ID>:website-uptime-alerts"
    }
  ]
}
```

8. Click **Next**, set **Policy name** to `UptimeMonitorPolicy`, and click **Create policy**.

> **Why both `s3:GetObject` and `s3:PutObject`?** The Lambda reads the previous `status.json` first so it only emails you when a site *newly* goes down, then writes the updated `status.json`.

---

### Step 4: Create the Lambda Function & Function URL

1. Open **Lambda** (same region) → click **Create function**.
2. Choose **Author from scratch**.
3. **Function name:** `website-uptime-checker`.
4. **Runtime:** **Node.js 22.x** (or **Node.js 20.x** — both include AWS SDK v3 and native `fetch()`).
5. **Architecture:** `x86_64`.
6. Expand **Change default execution role** → select **Use an existing role** → pick `website-uptime-monitor-lambda-role`.
7. Click **Create function**.
8. **Add the code:**
   - In the **Code** tab, open the default `index.mjs` file (if it is named `index.js`, right-click → rename it to `index.mjs` so ES module `import`/`export` syntax works).
   - Replace all code with the contents of [`lambda/index.mjs`](lambda/index.mjs).
   - Click **Deploy**.
9. **Increase the timeout:**
   - Go to **Configuration** → **General configuration** → click **Edit**.
   - Change **Timeout** to `0 min 30 sec` → click **Save**.
10. **Add environment variables:**
    - Go to **Configuration** → **Environment variables** → click **Edit** → **Add environment variable**.
    - Add both:

    | Key | Value |
    |---|---|
    | `BUCKET_NAME` | Your S3 bucket name (e.g. `uptime-monitor-yourname-2026`) |
    | `SNS_TOPIC_ARN` | Your SNS Topic ARN from Step 2 |

    - Click **Save**.
11. **Create the Function URL (for the "Check Now" button):**
    - Go to **Configuration** → **Function URL** → click **Create function URL**.
    - **Auth type:** **NONE** *(public HTTPS endpoint; anyone with the URL can trigger a check)*.
    - **Leave "Configure cross-origin resource sharing (CORS)" UNCHECKED.**
      > **Why?** `lambda/index.mjs` already sends `Access-Control-Allow-Origin: *` in its response headers. If you enable CORS in *both* places, the browser receives duplicate `*, *` headers and **blocks** the request!
    - Click **Save**.
    - Copy the **Function URL** (looks like `https://abc123.lambda-url.<region>.on.aws/`) into your **My Values** table.

---

### Step 5: Test the Lambda Function Manually

1. On the Lambda function page, open the **Test** tab.
2. Leave the default event JSON (`{}`) or give it a name like `manual-check`, and click **Test**.
3. **Expected result:**
   - Status is **Succeeded** with `statusCode: 200`.
   - Open your S3 bucket → **Objects** tab → click **Refresh**: `status.json` is now there!
   - Open your email inbox (**check Spam**): you should receive an alert email listing `httpbin.org/status/500` and `offline-test-website.com` as Down (because this is the first run).

---

### Step 6: Create the 5-Minute Schedule (EventBridge Scheduler)

1. Open **Amazon EventBridge** (same region).
2. In the left menu under **Scheduler**, click **Schedules** → **Create schedule**.
3. **Step 1 — Specify schedule detail:**
   - **Schedule name:** `uptime-monitor-5min-trigger`
   - **Schedule group:** `default`
   - **Occurrence:** **Recurring schedule**
   - **Schedule type:** **Rate-based schedule**
   - **Rate expression:** Value `5`, Unit **minutes**
   - **Flexible time window:** **Off**
   - Click **Next**.
4. **Step 2 — Select target:**
   - Under **Target API**, select **AWS Lambda** → **Invoke**.
   - **Lambda function:** choose `website-uptime-checker`.
   - Leave **Payload** empty (or `{}`).
   - Click **Next**.
5. **Step 3 — Settings:**
   - Under **Permissions**, select **Create new role for this schedule**.
   - Click **Next**.
6. **Step 4 — Review and create schedule:**
   - Confirm **Schedule state** is **Enabled** → click **Create schedule**.

---

### Step 7: Configure & Upload the Frontend to S3

1. Open [`frontend/app.js`](frontend/app.js) in a text editor.
2. On **line 4**, replace the `LAMBDA_FUNCTION_URL` value with **your** Lambda Function URL from Step 4:
   ```javascript
   const LAMBDA_FUNCTION_URL = "https://YOUR-ID.lambda-url.ap-south-1.on.aws/";
   ```
   *(If you leave it empty `""`, the **Check Now** button still works by re-reading the latest `status.json` written by EventBridge.)*
3. Save the file.
4. Open your S3 bucket → **Objects** tab → click **Upload**.
5. Click **Add files** and select **`index.html`**, **`style.css`**, and **`app.js`** from the `frontend/` folder *(upload the 3 files directly, **not** the `frontend` folder itself)*.
6. Click **Upload** → wait until all 3 succeed → click **Close**.
7. Open your **S3 Website URL** from Step 1 in your browser.

---

## Verification Checklist

| Check | How to verify | Expected result |
|---|---|---|
| Dashboard loads | Open your S3 Website URL | 3 website cards appear (`google.com` **Online**, other 2 **Down**) |
| Live button works | Click **Check Now** | Spinner shows briefly, then **Last checked** timestamp updates |
| `status.json` exists | S3 bucket → **Objects** | `status.json` is listed and updated |
| Email alert arrived | Open inbox / Spam | `[ALERT] Website Down: ...` email received on first down detection |
| Auto schedule runs | Wait 6 minutes → check **CloudWatch → Log groups → `/aws/lambda/website-uptime-checker`** | New log streams appear every ~5 minutes |

---

## Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| **Check Now** shows a **CORS error** in browser DevTools (`F12 → Console`) | Function URL CORS **and** Lambda code CORS are both turned on | In Lambda → **Configuration → Function URL → Edit**, **uncheck** CORS and Save *(since `lambda/index.mjs` already sends CORS headers)* |
| Dashboard says *"Could not fetch uptime status"* | `status.json` does not exist yet or bucket is not public | Run Step 5 (**Test** Lambda) so `status.json` is created; verify Step 1 bucket policy and unticked Block Public Access |
| `403 Forbidden` when opening website | Missing/wrong bucket policy or `index.html` inside a subfolder | Ensure `index.html`, `style.css`, `app.js` are at the bucket root (not inside `frontend/`) and check `<YOUR_BUCKET_NAME>` in the bucket policy |
| Syntax error in Lambda (`Cannot use import statement outside a module`) | File was saved as `index.js` instead of `index.mjs` | Rename the file to `index.mjs` in the Lambda code editor and click **Deploy** |
| `AccessDenied` in CloudWatch logs | IAM role missing `s3:GetObject`, `s3:PutObject`, or `sns:Publish` | Double-check the inline policy ARN matches your exact bucket name, region, and account ID |
| No email alert arrives | SNS subscription is still *Pending confirmation*, or email is in Spam | Check Spam and click **Confirm subscription**; verify `SNS_TOPIC_ARN` env var in Lambda |
| Lambda times out | Default 3-second timeout | Set **Timeout** to `30 seconds` under **General configuration** |
| No second email arrives when site is still down | Intentional behavior! | Lambda only emails when a site *transitions* to Down (prevents spamming you every 5 minutes) |

---

## Security Notes

- The S3 bucket is public **only** to serve the static dashboard and `status.json`. Do not store private files in it.
- The Lambda Function URL uses `Auth type: NONE` so the browser can call it without login. For production, add throttling/API Gateway or rely on the 5-minute EventBridge schedule alone (leave `LAMBDA_FUNCTION_URL = ""`).
- Never commit personal email addresses, AWS account IDs, or live Function URLs if you push your copy to a public repo.

---

## Cleanup (Avoid Charges)

1. **EventBridge Scheduler:** delete `uptime-monitor-5min-trigger`.
2. **Lambda:** delete `website-uptime-checker`.
3. **CloudWatch:** delete log group `/aws/lambda/website-uptime-checker`.
4. **SNS:** delete subscription and topic `website-uptime-alerts`.
5. **S3:** open your bucket → **Empty** → **Delete** the bucket.
6. **IAM:** delete role `website-uptime-monitor-lambda-role` and the auto-created EventBridge Scheduler execution role.

---

## Optional: Update Script (`deploy.ps1`)

If you already created the AWS resources above and want to quickly push code/frontend edits from Windows PowerShell, edit the variables at the top of [`deploy.ps1`](deploy.ps1) (`$region`, `$bucketName`, `$email`) to match **your** values before running `.\deploy.ps1`.
