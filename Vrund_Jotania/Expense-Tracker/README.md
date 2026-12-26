> ← [All Projects](../../README.md) / [Vrund Jotania](../README.md) / **Personal Expense Tracker**

# Simple Serverless Personal Expense Tracker

> **Live Demo:** http://expense-tracker-134911380977.s3-website-ap-southeast-2.amazonaws.com *(Author's deployed copy — follow the guide below to build your own.)*

![Personal Expense Tracker Dashboard](screenshots/01-web-app.png)

A lightweight, beginner-friendly Personal Expense Tracker built with **HTML, CSS, Vanilla JavaScript**, and **AWS Serverless Services** (S3, Cognito, API Gateway REST API, Lambda, DynamoDB, and IAM).

Each user signs up with their own email and password, and **only sees and deletes their own expenses** (isolated by their Cognito user ID).

> **Level:** Intermediate  |  **Cost:** Free Tier / ~\$0 for workshop use  |  **Time:** ~45–60 minutes

---

## Features

- **Add & Track Expenses in ₹ (INR):** title, amount, category (`Food`, `Travel`, `Shopping`, `Education`, `Other`), and date
- **Dashboard Summary:** monthly total, transaction count, and recent items
- **Strict User Isolation:** expenses are keyed by each user's Cognito `sub` UUID in DynamoDB
- **Offline Demo Mode:** open `frontend/index.html` locally without AWS configured to try the UI using `localStorage`

---

## Folder Structure

```text
Expense-Tracker/
├── frontend/
│   ├── index.html          # Single-page UI
│   ├── style.css           # Minimal styling
│   └── script.js           # UI, Fetch API, and Cognito auth (configure AWS_CONFIG here)
├── backend/
│   ├── addExpense/
│   │   └── index.js        # POST /expenses Lambda
│   ├── getExpenses/
│   │   └── index.js        # GET /expenses Lambda
│   └── deleteExpense/
│       └── index.js        # DELETE /expenses/{id} Lambda
├── deploy.js               # Optional automated Node.js + AWS CLI deployment script
└── README.md               # This guide
```

> **Note:** Use the top-level `frontend/` and `backend/` folders when following this guide (ignore the duplicate `expense-tracker/` subfolder and pre-built `.zip` files).

---

## Architecture Diagram

```text
User Browser (Static HTML/CSS/JS hosted on Amazon S3)
   │
   ├── 1. Sign up / Sign in ──────────────► Amazon Cognito User Pool (returns JWT ID token)
   │
   └── 2. API calls + Authorization JWT ──► API Gateway (REST API + Cognito Authorizer)
                                               │
                 ┌─────────────────────────────┼─────────────────────────────┐
                 ▼                             ▼                             ▼
          POST /expenses                GET /expenses             DELETE /expenses/{id}
          Lambda: addExpense            Lambda: getExpenses       Lambda: deleteExpense
                 │                             │                             │
                 └─────────────────────────────┼─────────────────────────────┘
                                               ▼
                                       Amazon DynamoDB
                                       Table: Expenses
                                       (PK: userId, SK: expenseId)
```

---

## Prerequisites

- An AWS account with a billing alert enabled (**Billing and Cost Management → Budgets → Zero spend budget**)
- Pick **one AWS Region** (for example `ap-south-1` Mumbai) and stay in it for every step below *(IAM is global)*
- A valid email address (to receive Cognito's sign-up verification code)

---

## My Values (Keep Handy as You Go)

| Value | Example | Your Value |
|---|---|---|
| **AWS Region** | `ap-south-1` | |
| **12-digit Account ID** | `123456789012` *(top-right account menu)* | |
| **Cognito User Pool ID** | `ap-south-1_xxxxxxxxx` | |
| **Cognito App Client ID** | `1a2b3c4d5e6f7g8h9i0j` | |
| **API Gateway Invoke URL** | `https://abc123.execute-api.<region>.amazonaws.com/prod` | |
| **S3 Bucket Name** | `expense-tracker-yourname-2026` | |
| **S3 Website URL** | `http://<bucket>.s3-website.<region>.amazonaws.com` | |

---

## Step-by-Step Guide (AWS Console)

Follow the steps **in order**. No screenshots are needed.

### Step 1: Create the DynamoDB Table

1. Open **DynamoDB** (your chosen region) → left menu **Tables** → click **Create table**.
2. **Table name:** `Expenses`.
3. **Partition key:** `userId` (type: **String**).
4. **Sort key:** `expenseId` (type: **String**).
5. Under **Table settings**, select **Customize settings**.
6. Under **Capacity mode**, select **On-demand**.
7. Click **Create table** and wait until status is **Active**.

**Why this key design?** Querying by Partition Key `userId` returns only the logged-in user's expenses fast and cheaply (no full table scan).

---

### Step 2: Create the IAM Role for Lambda

1. Open **IAM** → left menu **Roles** → click **Create role**.
2. **Trusted entity type:** **AWS service** → **Use case:** **Lambda** → click **Next**.
3. Search for and tick **`AWSLambdaBasicExecutionRole`** (allows CloudWatch Logs) → click **Next**.
4. **Role name:** `ExpenseTrackerLambdaRole` → click **Create role**.
5. Open `ExpenseTrackerLambdaRole` → click **Add permissions** → **Create inline policy**.
6. Switch to the **JSON** tab, paste the policy below, and replace `<REGION>` and `<YOUR_ACCOUNT_ID>`:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DynamoDBExpenseAccess",
      "Effect": "Allow",
      "Action": [
        "dynamodb:PutItem",
        "dynamodb:GetItem",
        "dynamodb:Query",
        "dynamodb:DeleteItem"
      ],
      "Resource": "arn:aws:dynamodb:<REGION>:<YOUR_ACCOUNT_ID>:table/Expenses"
    }
  ]
}
```

7. Click **Next**, name the policy `ExpenseTrackerDynamoDBPolicy`, and click **Create policy**.

> Do **not** use `ddb-policy.json` directly without replacing the account ID and region inside it.

---

### Step 3: Create the 3 Lambda Functions

Repeat these steps for **`addExpense`**, **`getExpenses`**, and **`deleteExpense`**:

1. Open **Lambda** (same region) → click **Create function**.
2. Choose **Author from scratch**.
3. **Function name:** `addExpense` *(then `getExpenses`, then `deleteExpense`)*.
4. **Runtime:** **Node.js 20.x** *(or **Node.js 22.x** — both include AWS SDK v3; no `npm install` needed)*.
5. **Architecture:** `x86_64`.
6. Expand **Change default execution role** → select **Use an existing role** → pick `ExpenseTrackerLambdaRole`.
7. Click **Create function**.
8. **Paste the code (important `.js` note!):**
   - Because the backend files use CommonJS (`require(...)`), make sure the file inside the Lambda code editor is named **`index.js`** *(if the editor created `index.mjs`, right-click it → rename to `index.js`)*.
   - Replace its content with the matching file:
     - `addExpense` ← [`backend/addExpense/index.js`](backend/addExpense/index.js)
     - `getExpenses` ← [`backend/getExpenses/index.js`](backend/getExpenses/index.js)
     - `deleteExpense` ← [`backend/deleteExpense/index.js`](backend/deleteExpense/index.js)
   - Click **Deploy**.
9. Under **Code → Runtime settings**, confirm **Handler** is `index.handler`.
10. *(Optional)* Under **Configuration → Environment variables**, the code defaults to `TABLE_NAME = Expenses`.

---

### Step 4: Create the Amazon Cognito User Pool

1. Open **Amazon Cognito** (same region) → left menu **User pools** → click **Create user pool**.
2. In the current Cognito console wizard (**Set up resources for your application**):
   - **Application type:** select **Single-page application (SPA)**.
   - **Name your application:** `ExpenseTrackerWebClient`.
   - **Options for sign-in identifiers:** tick **Email** *(untick others if not needed)*.
   - **Required attributes for sign-up:** keep **email** *(or leave defaults)*.
   - Click **Create user directory**.
3. *(If your console shows the older multi-step wizard instead:)*
   - Sign-in option: **Email** → Password policy: default → MFA: **No MFA** → Self-registration: **Enabled**, verify email → Message delivery: **Send email with Cognito** → User pool name: `ExpenseTrackerUserPool` → App client name: `ExpenseTrackerWebClient` → **Don't generate a client secret** → **Create user pool**.
4. **Copy your IDs:**
   - Open your new User pool → on **Overview**, copy the **User pool ID** into your **My Values** table.
   - In the left menu, open **Applications → App clients** (or **App integration → App client list**) → click **`ExpenseTrackerWebClient`**.
   - Copy the **Client ID** into your **My Values** table.
5. **CRITICAL — Enable `ALLOW_USER_PASSWORD_AUTH`:**
   - Still inside **`ExpenseTrackerWebClient`**, find **App client information** (or **Authentication flows**) and click **Edit**.
   - Tick **`ALLOW_USER_PASSWORD_AUTH`** *(sign in with username & password)*.
   - Also keep **`ALLOW_REFRESH_TOKEN_AUTH`** ticked.
   - Click **Save changes**.
   > Without `ALLOW_USER_PASSWORD_AUTH`, the login form in `frontend/script.js` will fail!

6. *(Optional)* Under **Authentication → Sign-in / Security** (or **Multi-factor authentication**), confirm MFA is **Off** and password policy matches what you want (default minimum 8 characters, uppercase, lowercase, number).

---

### Step 5: Create the API Gateway (REST API)

1. Open **API Gateway** (same region) → click **Create API**.
2. Find **REST API** *(NOT HTTP API, NOT Private)* → click **Build**.
3. **API details:** choose **New API**, **API name:** `ExpenseTrackerAPI`, **API endpoint type:** **Regional** → click **Create API**.

#### 5A. Create the Cognito Authorizer
1. In the left menu, click **Authorizers** → click **Create authorizer**.
2. **Authorizer name:** `CognitoAuth`.
3. **Authorizer type:** **Cognito**.
4. **Cognito user pool:** select your user pool from Step 4.
5. **Token source:** `Authorization` *(exact capitalization!)*.
6. Click **Create authorizer**.

#### 5B. Create Resources & Methods (Enable Lambda Proxy Integration!)

1. Click **Resources** in the left menu.
2. Select `/` → click **Create resource**:
   - **Resource name:** `expenses` → click **Create resource**.
3. Select **`/expenses`** → click **Create method**:
   - **Method type:** `POST`
   - **Integration type:** **Lambda function**
   - **TURN ON "Lambda proxy integration"** *(mandatory — otherwise the Lambda receives the wrong event format!)*
   - **Lambda function:** `addExpense`
   - Click **Create method**.
4. With `POST` selected under `/expenses`, open the **Method request** tab → click **Edit**:
   - **Authorization:** select **`CognitoAuth`** → click **Save**.
5. Select **`/expenses`** again → click **Create method**:
   - **Method type:** `GET`
   - **Integration type:** **Lambda function**
   - **TURN ON "Lambda proxy integration"**
   - **Lambda function:** `getExpenses`
   - Click **Create method**.
6. With `GET` selected under `/expenses`, open **Method request** → **Edit** → **Authorization:** **`CognitoAuth`** → **Save**.
7. Select **`/expenses`** → click **Create resource**:
   - **Resource name:** `{id}` *(include the curly braces!)* → click **Create resource**.
8. Select **`/expenses/{id}`** → click **Create method**:
   - **Method type:** `DELETE`
   - **Integration type:** **Lambda function**
   - **TURN ON "Lambda proxy integration"**
   - **Lambda function:** `deleteExpense`
   - Click **Create method**.
9. With `DELETE` selected under `/expenses/{id}`, open **Method request** → **Edit** → **Authorization:** **`CognitoAuth`** → **Save**.

#### 5C. Enable CORS
1. Select **`/expenses`** → click **Enable CORS**:
   - **Gateway responses:** tick *Default 4XX* and *Default 5XX* *(helps show real errors instead of CORS errors if auth fails)*.
   - **Access-Control-Allow-Methods:** tick `GET`, `POST`, `OPTIONS`.
   - **Access-Control-Allow-Headers:** ensure `Content-Type,Authorization,X-User-Id` are allowed (or leave defaults if they include `Content-Type,Authorization`).
   - Click **Save**.
2. Select **`/expenses/{id}`** → click **Enable CORS**:
   - **Gateway responses:** tick *Default 4XX* and *Default 5XX*.
   - **Access-Control-Allow-Methods:** tick `DELETE`, `OPTIONS`.
   - Click **Save**.

#### 5D. Deploy the API
1. Click the **Deploy API** button (top-right of Resources).
2. **Stage:** **`*New stage*`**.
3. **Stage name:** `prod`.
4. Click **Deploy**.
5. Copy the **Invoke URL** (e.g. `https://abc123.execute-api.ap-south-1.amazonaws.com/prod`) into your **My Values** table.

> **Important:** Whenever you change any API Gateway method, authorizer, or CORS setting later, you must click **Deploy API** → stage **`prod`** again for changes to take effect!

---

### Step 6: Connect the Frontend & Host on S3

1. Open [`frontend/script.js`](frontend/script.js) in a text editor and update `AWS_CONFIG` at the top with **your own** values from your **My Values** table:

```javascript
const AWS_CONFIG = {
  // 1. Your API Gateway Invoke URL (ending in /prod, no trailing slash):
  apiBaseUrl: "https://YOUR-API-ID.execute-api.ap-south-1.amazonaws.com/prod",

  // 2. Your Cognito details:
  cognito: {
    region: "ap-south-1",
    userPoolId: "ap-south-1_xxxxxxxxx",
    clientId: "1a2b3c4d5e6f7g8h9i0j"
  }
};
```

2. Save the file.
3. Open **S3** (same region) → click **Create bucket**.
4. **Bucket name:** globally unique, e.g. `expense-tracker-yourname-2026`.
5. Under **Block Public Access settings**, **untick** *"Block all public access"* and tick the acknowledgement box.
6. Click **Create bucket**.
7. Open the bucket → **Properties** tab → **Static website hosting** → **Edit** → **Enable** → **Index document:** `index.html` → **Save changes**.
8. Go to **Permissions** tab → **Bucket policy** → **Edit**, paste the JSON below (replace `<YOUR_BUCKET_NAME>`), and click **Save changes**:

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

9. Go to **Objects** tab → click **Upload** → select `index.html`, `style.css`, and `script.js` from `frontend/` *(the 3 files directly, **not** the folder)* → click **Upload**.
10. Open the **Bucket website endpoint** URL in your browser!

---

## Testing Checklist

1. **Demo Mode (optional):** Open `frontend/index.html` locally without AWS configured → confirm the **Local Demo Mode** badge appears and adding/deleting works with `localStorage`.
2. **Sign up:** On your S3 Website URL, register with your real email and a strong password (8+ chars, uppercase, lowercase, number).
3. **Verify email:** Enter the verification code sent to your inbox (**check Spam**).
4. **Sign in:** Log in with that email and password.
5. **Add an expense:** Add a sample expense (e.g. `Lunch`, `250`, `Food`). Verify it appears on the dashboard and inside **DynamoDB → Tables → Expenses → Explore table items**.
6. **Refresh page:** Confirm the expense loads back from DynamoDB.
7. **Delete expense:** Delete the item and verify it disappears from DynamoDB.
8. **User isolation test:** Sign up with a **second** email → confirm the second account cannot see the first account's expenses!

---

## Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| Login fails with `USER_PASSWORD_AUTH flow not enabled` | App client auth flow missing | Cognito → User pool → **App clients** → `ExpenseTrackerWebClient` → **Edit** → tick **`ALLOW_USER_PASSWORD_AUTH`** → **Save changes** |
| Login fails with `Client ... is configured for secret` | App client generated a secret | Create a **Public / Single-page application** app client without a client secret |
| `502 Bad Gateway` / `Internal Server Error` from API | Lambda proxy integration was left off, or file named `index.mjs` | Turn **ON** Lambda proxy integration for all 3 methods, rename code file to `index.js`, redeploy API (`prod`) |
| `401 Unauthorized` on `/expenses` | Missing/wrong authorizer, or forgot to redeploy API | Verify `CognitoAuth` uses Token source `Authorization`, is attached to `POST`, `GET`, `DELETE`, and click **Deploy API → prod** |
| Browser console shows **CORS error** | CORS not enabled on `/expenses` or `/expenses/{id}`, or API not redeployed | Enable CORS on **both** resources and click **Deploy API → prod** |
| `AccessDeniedException` on DynamoDB in CloudWatch Logs | IAM inline policy ARN mismatch | Check region, 12-digit account ID, and table name `Expenses` in `ExpenseTrackerDynamoDBPolicy` |
| `403 Forbidden` when opening website | Bucket policy or Block Public Access wrong | Untick Block Public Access, check `<YOUR_BUCKET_NAME>`, upload files at bucket root |

---

## Security Notes

- In **production**, remove the `x-user-id` header and `queryStringParameters.userId` fallback lines in `backend/*/index.js` so `userId` comes **only** from the verified Cognito token (`event.requestContext.authorizer.claims.sub`). Those fallbacks exist solely for quick console testing.
- Never commit real AWS account IDs or live User Pool/API endpoints to public repositories.
- The S3 bucket is public only for static frontend hosting — never upload private files to it.

---

## Cleanup (Avoid Charges)

1. **S3:** open your bucket → **Empty** → **Delete**.
2. **API Gateway:** delete `ExpenseTrackerAPI`.
3. **Lambda:** delete `addExpense`, `getExpenses`, and `deleteExpense`.
4. **CloudWatch:** delete log groups `/aws/lambda/addExpense`, `/aws/lambda/getExpenses`, and `/aws/lambda/deleteExpense`.
5. **Cognito:** delete your User Pool.
6. **DynamoDB:** delete the `Expenses` table.
7. **IAM:** delete role `ExpenseTrackerLambdaRole`.

---

## Quick Viva / Interview Q&A

1. **Why is this serverless?** No EC2 servers to patch or manage; AWS scales Lambda, API Gateway, DynamoDB, and Cognito automatically.
2. **Why DynamoDB over MySQL?** No connection pooling headaches with Lambda, single-digit millisecond latency, and pay-per-request (On-demand) fits low traffic for ~\$0.
3. **How are users isolated?** API Gateway verifies the Cognito JWT and passes the user's `sub` UUID; DynamoDB uses `userId` as the **Partition Key** so `Query` and `Delete` only ever touch that user's records.
4. **Why are there no AWS secret keys in `script.js`?** Hardcoding AWS keys in browser JavaScript is insecure. Cognito issues short-lived signed JWT tokens instead.
