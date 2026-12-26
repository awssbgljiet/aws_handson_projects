# AWS Hands-On Projects

Self-paced AWS serverless projects built for learning by doing. Complete them in order — each project introduces a few more AWS services while keeping costs minimal (most fit within Free Tier / very low usage).

> **Tip:** Enable an **AWS Budgets** zero-spend alert before starting, work in **one region** (e.g. `ap-south-1` Mumbai), and always run the **Cleanup** section at the end of each guide.

## Recommended Learning Order

| # | Project | Level | Services Used | What It Builds |
|---|---|---|---|---|
| 1 | [`aws-ec2-scheduler`](aws-ec2-scheduler/README.md) | Beginner → Intermediate | EC2, EventBridge Scheduler, Lambda, IAM, CloudWatch | Auto stop/start tagged EC2 instances on a weekday schedule (no frontend or CORS) |
| 2 | [`aws-serverless-contact-form`](aws-serverless-contact-form/README.md) | Beginner → Intermediate | S3 (static site), API Gateway, Lambda, DynamoDB, SES, IAM, CloudWatch | Public contact form that stores messages and emails the admin |
| 3 | [`aws-serverless-image-gallery`](aws-serverless-image-gallery/README.md) | Intermediate | S3 (private + pre-signed POST), API Gateway, Lambda, DynamoDB, IAM, CloudWatch *(+ optional CloudFront OAC & Vercel)* | Image upload gallery with delete tokens (**Phase 1:** working local app, **Phase 2:** CloudFront + Vercel) |

## Standard Folder Structure

Every project follows the same layout:

```text
<project>/
├── README.md        # Step-by-step guide, "My Values" sheet, testing, cleanup
├── lambda/          # Lambda function code (Python)
├── iam/             # Least-privilege IAM policy JSON
├── s3/              # Bucket policy / CORS config JSON (when used)
├── frontend/        # Static HTML/CSS/JS frontend (when used)
├── tests/           # Lambda console test event JSONs (when used)
└── screenshots/     # Reference screenshots (account IDs/emails redacted)
```

## Quick Tips Before You Start

- **Use AWS CloudShell** (browser terminal icon in the AWS Console toolbar) if you don't want to set up CLI tools locally or deal with Windows PowerShell vs Bash quoting differences.
- **Check placeholders carefully** (`<REGION>`, `<YOUR_ACCOUNT_ID>`, `<YOUR_BUCKET_NAME>`, `YOUR-API-ID`) — each README includes a **My Values** table at the top of the guide to keep them in one place.
- **Test inside-out:** test Lambda first, then API Gateway, then the browser UI.
- **Never commit secrets or real config files:** `aws-serverless-image-gallery/.gitignore` already ignores `frontend/config.js` and build outputs.

---

Built by the **AWS Student Builders Group, LJIET** (Author: Mithil Dave).
