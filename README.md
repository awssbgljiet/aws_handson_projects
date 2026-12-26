# AWS Hands-On Projects

Welcome! This folder contains **9 self-paced AWS serverless projects** organized into **3 tracks** (from beginner console walkthroughs to full-stack apps deployed with Terraform / AWS SAM).

Every project README is written step-by-step so you can build it **on your own without screenshots**.

---

## Repository Hierarchy

```text
aws_handson_projects/
├── README.md                                  # You are here (all tracks & quick start)
├── Mithil_Dave/                               # Track 1: AWS Console Hands-On
│   ├── README.md
│   ├── aws-ec2-scheduler/README.md
│   ├── aws-serverless-contact-form/README.md
│   └── aws-serverless-image-gallery/README.md
├── Vrund_Jotania/                             # Track 2: Serverless Web Apps
│   ├── README.md
│   ├── Website-Uptime-Monitor/README.md
│   ├── PDF-Converter/README.md
│   └── Expense-Tracker/README.md
└── Yash_Kshatriya/                            # Track 3: Full-Stack Apps (IaC)
    ├── README.md
    ├── dropvault/README.md
    ├── quibble/README.md
    └── repoledger/README.md
```

---

## Live Demos

Try these deployed web apps right away (you will deploy your own copy when following each guide):

- **Website Uptime Monitor:** http://uptime-monitor-134911380977-syd.s3-website-ap-southeast-2.amazonaws.com
- **PDF Document Converter:** http://pdf-web-e0aa45e9.s3-website-ap-southeast-2.amazonaws.com
- **Personal Expense Tracker:** http://expense-tracker-134911380977.s3-website-ap-southeast-2.amazonaws.com
- **DropVault:** https://dropvault.d1m5hv4o1y7mm2.amplifyapp.com
- **Quibble:** https://quibble-frontendbucket-xbdspxx14ytn.s3.ap-south-1.amazonaws.com/index.html
- **RepoLedger:** https://b5f85zvfrc.execute-api.ap-south-1.amazonaws.com/o

---

## Before You Start (Do This Once)

1. **Pick one AWS Region** (for example `ap-south-1` Mumbai) and stay in that same region for every step of a project. *(IAM and CloudFront are global.)*
2. **Set a spending alert:** In the AWS Console, search for **Billing and Cost Management** → **Budgets** → **Create budget** → **Use a template (simplified)** → **Zero spend budget** and enter your email.
3. **Never share or commit secrets:** Do not paste AWS Access Keys into frontend code, and never upload real config files or personal account IDs to GitHub.
4. **Always run the Cleanup section** when you finish a workshop project so you don't get surprise charges.
5. **Quick tip for CLI commands:** You can use **AWS CloudShell** (the `>_` terminal icon in the top AWS Console toolbar) so you don't need to install anything locally.

---

## Choose Your Track

### Track 1: AWS Console Hands-On (Beginner → Intermediate)
Best if you are learning AWS for the first time. Everything is done step-by-step in the **AWS Management Console**.

| # | Project | Level | Services Used | What You Build |
|---|---|---|---|---|
| 1 | [EC2 Auto Start/Stop Scheduler](Mithil_Dave/aws-ec2-scheduler/README.md) | Beginner → Intermediate | EC2, EventBridge Scheduler, Lambda, IAM, CloudWatch | Automatically stop tagged EC2 instances at night and start them in the morning |
| 2 | [Serverless Contact Form](Mithil_Dave/aws-serverless-contact-form/README.md) | Beginner → Intermediate | S3, API Gateway (HTTP API), Lambda, DynamoDB, SES, IAM, CloudWatch | Public contact form that saves messages and emails the admin |
| 3 | [Serverless Image Gallery](Mithil_Dave/aws-serverless-image-gallery/README.md) | Intermediate | S3 (private + pre-signed POST), API Gateway, Lambda, DynamoDB, IAM *(optional: CloudFront + Vercel)* | Image upload gallery with delete tokens |

*(See [Mithil_Dave/README.md](Mithil_Dave/README.md) for the recommended order in this track.)*

---

### Track 2: Serverless Web Apps (Beginner → Intermediate)
Simple HTML/CSS/JS frontends connected to AWS serverless backends. Each README includes a complete **AWS Console step-by-step guide** (plus optional scripts).

| # | Project | Level | Services Used | What You Build |
|---|---|---|---|---|
| 4 | [Website Uptime Monitor](Vrund_Jotania/Website-Uptime-Monitor/README.md) | Beginner | S3, Lambda (Function URL), EventBridge Scheduler, SNS, IAM, CloudWatch | Dashboard that checks websites every 5 minutes and sends email alerts when one goes down |
| 5 | [PDF Document Converter](Vrund_Jotania/PDF-Converter/README.md) | Beginner | S3 (2 buckets + lifecycle), API Gateway (HTTP API), Lambda (zip), IAM, CloudWatch | Text / `.txt` to downloadable PDF converter with temporary 1-hour pre-signed links |
| 6 | [Personal Expense Tracker](Vrund_Jotania/Expense-Tracker/README.md) | Intermediate | S3, Cognito, API Gateway (REST API), Lambda, DynamoDB, IAM, CloudWatch | Authenticated expense tracker with per-user data isolation (includes offline Demo Mode) |

*(See [Vrund_Jotania/README.md](Vrund_Jotania/README.md) for this track's index.)*

---

### Track 3: Full-Stack Apps with Infrastructure as Code (Advanced)
Production-style applications deployed with **Terraform** or **AWS SAM** (and runnable locally with Docker). Open these after you are comfortable with Tracks 1 & 2.

| # | Project | Level | Stack / Tooling | What You Build |
|---|---|---|---|---|
| 7 | [DropVault](Yash_Kshatriya/dropvault/README.md) | Advanced | Terraform, Lambda, S3, DynamoDB, SES, Amplify / CloudFront, React | Encrypted file-sharing app with expiring links, QR codes, quotas, and an admin panel |
| 8 | [Quibble](Yash_Kshatriya/quibble/README.md) | Advanced | AWS SAM, API Gateway (WebSocket + HTTP), Lambda, DynamoDB, S3, EventBridge, SNS | Real-time multiplayer quiz game for up to 250 players |
| 9 | [RepoLedger](Yash_Kshatriya/repoledger/README.md) | Advanced | AWS SAM, API Gateway (HTTP API), Lambda, DynamoDB, EventBridge, SSM, Express | GitHub traffic archive & public repository analytics app |

*(See [Yash_Kshatriya/README.md](Yash_Kshatriya/README.md) for this track's index.)*

---

## Need Help?
- **Test inside-out:** Test **Lambda** first, then **API Gateway / Function URL**, and finally the **browser UI**.
- **CORS error in browser?** Double-check that your allowed origin matches your website URL **exactly** (`http://` vs `https://`, no trailing `/`).
- **AccessDenied / Unauthorized?** Check your IAM policy resource ARNs (region, 12-digit account ID, bucket/table name).
- **Nothing changed after editing Lambda code?** Make sure you clicked **Deploy**.
