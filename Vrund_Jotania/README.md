> ← [All Projects](../README.md) / **Vrund Jotania**

# Vrund Jotania — AWS Hands-On Projects

Self-paced serverless web applications built with simple **HTML, CSS, Vanilla JavaScript**, and core AWS services. Complete them in order — each project README includes a complete **AWS Console step-by-step guide** (no screenshots needed).

> **Tip:** Enable an **AWS Budgets** zero-spend alert before starting, stay in **one region** for an entire project, and always run each guide's **Cleanup** section when finished.

## Recommended Learning Order

| # | Project | Level | Services Used | Live Demo |
|---|---|---|---|---|
| 1 | [`Website-Uptime-Monitor`](Website-Uptime-Monitor/README.md) | Beginner | S3, Lambda (Function URL), EventBridge Scheduler, SNS, IAM, CloudWatch | http://uptime-monitor-134911380977-syd.s3-website-ap-southeast-2.amazonaws.com |
| 2 | [`PDF-Converter`](PDF-Converter/README.md) | Beginner | S3 (2 buckets + lifecycle), API Gateway (HTTP API), Lambda (zip), IAM, CloudWatch | http://pdf-web-e0aa45e9.s3-website-ap-southeast-2.amazonaws.com |
| 3 | [`Expense-Tracker`](Expense-Tracker/README.md) | Intermediate | S3, Cognito, API Gateway (REST API), Lambda, DynamoDB, IAM, CloudWatch | http://expense-tracker-134911380977.s3-website-ap-southeast-2.amazonaws.com |

## Folder Structure

```text
Vrund_Jotania/
├── README.md                   # Track 2 index (you are here)
├── Website-Uptime-Monitor/
│   ├── README.md               # Step-by-step guide
│   ├── frontend/               # Static dashboard (HTML/CSS/JS)
│   └── lambda/                 # Node.js ES module (index.mjs)
├── PDF-Converter/
│   ├── README.md               # Step-by-step guide
│   ├── ARCHITECTURE.md         # Extra architecture notes
│   ├── frontend/               # Static UI (HTML/CSS/JS + config.js)
│   ├── backend/                # Python Lambda + lambda_deployment.zip
│   └── deploy/                 # Optional automated scripts
└── Expense-Tracker/
    ├── README.md               # Step-by-step guide
    ├── frontend/               # Static UI with Cognito auth + Demo Mode
    └── backend/                # 3 Node.js Lambdas (add, get, delete)
```

## Quick Tips Before You Start

- **Watch `.js` vs `.mjs` in Lambda:** `Website-Uptime-Monitor` uses `index.mjs` (ES modules); `Expense-Tracker` uses `index.js` (CommonJS).
- **Keep a "My Values" sheet:** each project README has a table at the top to record your bucket name, ARNs, and invoke URLs as you go.
- **Test inside-out:** test Lambda first, then the Function URL / API Gateway, and finally the browser UI.

---

Built by **Vrund Jotania** (`@Vrund2007`) for **AWS Student Builders Group, LJIET**.
