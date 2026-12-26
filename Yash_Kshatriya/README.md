> ← [All Projects](../README.md) / **Yash Kshatriya**

# Yash Kshatriya — AWS Hands-On Projects

Full-stack, production-style serverless applications deployed with **Terraform** or **AWS SAM**. Each project also supports running **locally with Docker** before deploying to AWS.

> **Tip:** Start with Tracks 1 & 2 first if you are new to AWS. Always run the **Cleanup / Tear down** steps when you finish testing on AWS.

## Recommended Learning Order

| # | Project | Level | IaC / Tooling | What It Builds | Live Demo |
|---|---|---|---|---|---|
| 1 | [`dropvault`](dropvault/README.md) | Advanced | Terraform, Lambda, S3, DynamoDB, SES, Amplify / CloudFront, React | Encrypted file-sharing app with expiring links, QR codes, quotas, and an admin panel | https://dropvault.d1m5hv4o1y7mm2.amplifyapp.com |
| 2 | [`quibble`](quibble/README.md) | Advanced | AWS SAM, API Gateway (WebSocket + HTTP), Lambda, DynamoDB, S3, EventBridge, SNS | Real-time multiplayer quiz game for up to 250 players | https://quibble-frontendbucket-xbdspxx14ytn.s3.ap-south-1.amazonaws.com/index.html |
| 3 | [`repoledger`](repoledger/README.md) | Advanced | AWS SAM, API Gateway (HTTP API), Lambda, DynamoDB, EventBridge, SSM, Express | GitHub traffic archive & public repository analytics app | https://b5f85zvfrc.execute-api.ap-south-1.amazonaws.com/o |

## Folder Structure

```text
Yash_Kshatriya/
├── README.md        # Track 3 index (you are here)
├── dropvault/
│   ├── README.md    # Overview, offline LocalStack & Terraform guide
│   ├── endpoints/   # Python Lambda handlers
│   ├── terraform/   # Full AWS infrastructure as code
│   ├── web/         # React 19 + Vite + Tailwind frontend
│   └── local/       # Offline LocalStack runner
├── quibble/
│   ├── README.md    # Overview, local dev & AWS SAM guide
│   ├── aws/         # SAM template, Node.js Lambdas, scripts & tests
│   └── public/      # Vanilla JS frontend (includes /deploy.html)
└── repoledger/
    ├── README.md    # Overview, local dev & AWS SAM guide
    ├── aws/         # SAM template
    ├── src/         # Backend logic (DynamoDB, GitHub API, metrics)
    ├── public/      # Frontend UI & charts
    └── scripts/     # GitHub App setup & deploy scripts
```

## Quick Tips Before You Start

- **Run locally first:** every project can be tested offline with **Docker** before touching your AWS account.
- **Required CLI tools:** AWS CLI (`aws configure`), Node.js 20+/22+, plus **Terraform** (DropVault) or **AWS SAM CLI** (Quibble & RepoLedger).
- **Never commit secrets:** keep `.env`, `terraform.tfvars`, and `.jwt-secret` strictly on your local machine (all are git-ignored).

---

Built by **Yash Kshatriya** (`@Yash19k`) for **AWS Student Builders Group, LJIET**.
