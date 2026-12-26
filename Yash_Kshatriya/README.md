# Yash Kshatriya — AWS Hands-On Projects

Full-stack, production-style serverless applications deployed with **Terraform** or **AWS SAM**. Each project also supports running **locally with Docker** before deploying to AWS.

> **Tip:** Start with the beginner AWS Console tracks first if you are new to AWS. Always run the **Cleanup / Tear down** steps when you finish testing on AWS.

## Projects

| # | Project | Level | IaC / Tooling | What It Builds |
|---|---|---|---|---|
| 1 | [`dropvault`](dropvault/README.md) | Advanced | Terraform, Lambda, S3, DynamoDB, SES, Amplify / CloudFront, React | Encrypted file-sharing app with expiring links, QR codes, quotas, and an admin panel |
| 2 | [`quibble`](quibble/README.md) | Advanced | AWS SAM, API Gateway (WebSocket + HTTP), Lambda, DynamoDB, S3, EventBridge, SNS | Real-time multiplayer quiz game for up to 250 players |
| 3 | [`repoledger`](repoledger/README.md) | Advanced | AWS SAM, API Gateway (HTTP API), Lambda, DynamoDB, EventBridge, SSM, Express | GitHub traffic archive & public repository analytics app |

---

Built by **Yash Kshatriya** (`@Yash19k`) for **AWS Student Builders Group, LJIET**.
