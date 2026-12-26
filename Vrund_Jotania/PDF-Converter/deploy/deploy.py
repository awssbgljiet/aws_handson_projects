"""
Automated Deployment Script for Cloud-Based PDF Converter
Deploys:
  1. S3 Storage Bucket (with 1-day auto-expiration lifecycle)
  2. S3 Static Website Hosting Bucket (publicly accessible frontend)
  3. IAM Role with least-privilege permissions for Lambda & S3
  4. AWS Lambda function (Python 3.12 with fpdf2)
  5. Amazon API Gateway HTTP API (with CORS and POST /convert route)
  6. Frontend configuration update and asset upload
  7. End-to-end verification test
"""

import json
import os
import sys
import time
import uuid
import mimetypes
from pathlib import Path
import boto3
from botocore.exceptions import ClientError

BASE_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = BASE_DIR / "backend"
FRONTEND_DIR = BASE_DIR / "frontend"
ZIP_PATH = BACKEND_DIR / "lambda_deployment.zip"

def get_session():
    session = boto3.Session()
    region = session.region_name or "ap-southeast-2"
    sts = session.client("sts")
    caller = sts.get_caller_identity()
    account_id = caller["Account"]
    print(f"[*] Authenticated as AWS Account: {account_id}")
    print(f"[*] Target Region: {region}")
    return session, region, account_id

def create_s3_buckets(session, region, suffix):
    s3 = session.client("s3", region_name=region)
    storage_bucket = f"pdf-storage-{suffix}"
    frontend_bucket = f"pdf-web-{suffix}"

    print(f"\n[1/6] Creating S3 Buckets...")

    # 1. Create PDF Storage Bucket
    print(f"  - Creating PDF storage bucket: {storage_bucket}...")
    try:
        if region == "us-east-1":
            s3.create_bucket(Bucket=storage_bucket)
        else:
            s3.create_bucket(
                Bucket=storage_bucket,
                CreateBucketConfiguration={"LocationConstraint": region}
            )
        print(f"    Bucket '{storage_bucket}' created.")
    except ClientError as e:
        if e.response["Error"]["Code"] in ["BucketAlreadyOwnedByYou", "BucketAlreadyExists"]:
            print(f"    Bucket '{storage_bucket}' already exists.")
        else:
            raise

    # Add 1-day lifecycle expiration rule to keep storage temporary
    print("    Configuring 1-day auto-deletion lifecycle rule...")
    s3.put_bucket_lifecycle_configuration(
        Bucket=storage_bucket,
        LifecycleConfiguration={
            "Rules": [
                {
                    "ID": "ExpireTemporaryPDFsAfter1Day",
                    "Status": "Enabled",
                    "Filter": {"Prefix": "generated-pdfs/"},
                    "Expiration": {"Days": 1}
                }
            ]
        }
    )

    # Add CORS to storage bucket for browser downloads if accessed directly
    s3.put_bucket_cors(
        Bucket=storage_bucket,
        CORSConfiguration={
            "CORSRules": [
                {
                    "AllowedHeaders": ["*"],
                    "AllowedMethods": ["GET", "HEAD"],
                    "AllowedOrigins": ["*"],
                    "MaxAgeSeconds": 3000
                }
            ]
        }
    )

    # 2. Create Frontend Website Bucket
    print(f"  - Creating Frontend website bucket: {frontend_bucket}...")
    try:
        if region == "us-east-1":
            s3.create_bucket(Bucket=frontend_bucket)
        else:
            s3.create_bucket(
                Bucket=frontend_bucket,
                CreateBucketConfiguration={"LocationConstraint": region}
            )
        print(f"    Bucket '{frontend_bucket}' created.")
    except ClientError as e:
        if e.response["Error"]["Code"] in ["BucketAlreadyOwnedByYou", "BucketAlreadyExists"]:
            print(f"    Bucket '{frontend_bucket}' already exists.")
        else:
            raise

    # Disable Block Public Access for static website hosting
    print("    Configuring public access for static website hosting...")
    s3.put_public_access_block(
        Bucket=frontend_bucket,
        PublicAccessBlockConfiguration={
            "BlockPublicAcls": False,
            "IgnorePublicAcls": False,
            "BlockPublicPolicy": False,
            "RestrictPublicBuckets": False
        }
    )

    # Enable Website Hosting
    s3.put_bucket_website(
        Bucket=frontend_bucket,
        WebsiteConfiguration={
            "IndexDocument": {"Suffix": "index.html"},
            "ErrorDocument": {"Key": "index.html"}
        }
    )

    # Apply public read bucket policy
    policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Sid": "PublicReadGetObject",
                "Effect": "Allow",
                "Principal": "*",
                "Action": "s3:GetObject",
                "Resource": f"arn:aws:s3:::{frontend_bucket}/*"
            }
        ]
    }
    s3.put_bucket_policy(Bucket=frontend_bucket, Policy=json.dumps(policy))
    print(f"    Website hosting enabled on '{frontend_bucket}'.")

    return storage_bucket, frontend_bucket

def setup_iam_role(session, account_id, storage_bucket):
    iam = session.client("iam")
    role_name = "pdf-converter-lambda-role"
    print(f"\n[2/6] Setting up IAM Role '{role_name}'...")

    trust_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Principal": {"Service": "lambda.amazonaws.com"},
                "Action": "sts:AssumeRole"
            }
        ]
    }

    try:
        resp = iam.create_role(
            RoleName=role_name,
            AssumeRolePolicyDocument=json.dumps(trust_policy),
            Description="Role for Cloud-Based PDF Converter Lambda function"
        )
        role_arn = resp["Role"]["Arn"]
        print(f"  - Created IAM Role: {role_arn}")
    except ClientError as e:
        if e.response["Error"]["Code"] == "EntityAlreadyExists":
            resp = iam.get_role(RoleName=role_name)
            role_arn = resp["Role"]["Arn"]
            print(f"  - Reusing existing IAM Role: {role_arn}")
        else:
            raise

    # Attach AWSLambdaBasicExecutionRole
    iam.attach_role_policy(
        RoleName=role_name,
        PolicyArn="arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
    )

    # Attach S3 Put/Get policy for the storage bucket
    s3_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Sid": "AllowS3PDFStorageAccess",
                "Effect": "Allow",
                "Action": [
                    "s3:PutObject",
                    "s3:GetObject"
                ],
                "Resource": f"arn:aws:s3:::{storage_bucket}/*"
            }
        ]
    }
    iam.put_role_policy(
        RoleName=role_name,
        PolicyName="pdf-converter-s3-access",
        PolicyDocument=json.dumps(s3_policy)
    )
    print("  - Attached S3 least-privilege policy to IAM Role.")
    
    # Wait for IAM role propagation
    print("  - Waiting 12 seconds for IAM role credentials to propagate in AWS...")
    time.sleep(12)
    return role_arn

def deploy_lambda(session, region, role_arn, storage_bucket):
    lambda_client = session.client("lambda", region_name=region)
    func_name = "pdf-converter-function"
    print(f"\n[3/6] Deploying AWS Lambda Function '{func_name}'...")

    # Ensure deployment package is fresh
    print("  - Building Lambda deployment package...")
    import sys
    sys.path.insert(0, str(BACKEND_DIR))
    import build_package as builder
    builder.build()

    with open(ZIP_PATH, "rb") as f:
        zip_bytes = f.read()

    env_vars = {
        "Variables": {
            "PDF_STORAGE_BUCKET": storage_bucket,
            "URL_EXPIRATION_SECONDS": "3600"
        }
    }

    try:
        resp = lambda_client.create_function(
            FunctionName=func_name,
            Runtime="python3.12",
            Role=role_arn,
            Handler="lambda_function.lambda_handler",
            Code={"ZipFile": zip_bytes},
            Description="Generates PDFs from plain text and saves to S3",
            Timeout=15,
            MemorySize=256,
            Environment=env_vars
        )
        func_arn = resp["FunctionArn"]
        print(f"  - Created Lambda function: {func_arn}")
    except ClientError as e:
        if e.response["Error"]["Code"] == "ResourceConflictException":
            print("  - Function already exists, updating code and configuration...")
            lambda_client.update_function_code(
                FunctionName=func_name,
                ZipFile=zip_bytes
            )
            # Wait for function update to finish
            waiter = lambda_client.get_waiter("function_updated")
            waiter.wait(FunctionName=func_name)

            resp = lambda_client.update_function_configuration(
                FunctionName=func_name,
                Runtime="python3.12",
                Role=role_arn,
                Handler="lambda_function.lambda_handler",
                Timeout=15,
                MemorySize=256,
                Environment=env_vars
            )
            func_arn = resp["FunctionArn"]
            print(f"  - Updated Lambda function: {func_arn}")
        else:
            raise

    # Wait for function to be active
    print("  - Waiting for Lambda function to be active...")
    waiter = lambda_client.get_waiter("function_active_v2")
    waiter.wait(FunctionName=func_name)
    return func_arn, func_name

def setup_api_gateway(session, region, account_id, func_arn, func_name):
    apigw = session.client("apigatewayv2", region_name=region)
    lambda_client = session.client("lambda", region_name=region)
    api_name = "pdf-converter-api"
    print(f"\n[4/6] Configuring Amazon API Gateway (HTTP API)...")

    # 1. Find or create HTTP API
    apis = apigw.get_apis()["Items"]
    api_id = None
    for api in apis:
        if api.get("Name") == api_name:
            api_id = api["ApiId"]
            print(f"  - Found existing API Gateway: {api_id}")
            break

    cors_config = {
        "AllowHeaders": ["Content-Type", "Authorization", "X-Requested-With"],
        "AllowMethods": ["POST", "OPTIONS"],
        "AllowOrigins": ["*"],
        "MaxAge": 3600
    }

    if not api_id:
        resp = apigw.create_api(
            Name=api_name,
            ProtocolType="HTTP",
            CorsConfiguration=cors_config,
            Description="HTTP API for PDF Document Converter"
        )
        api_id = resp["ApiId"]
        print(f"  - Created new HTTP API: {api_id}")
    else:
        apigw.update_api(
            ApiId=api_id,
            CorsConfiguration=cors_config
        )

    # 2. Find or create Lambda Integration
    integrations = apigw.get_integrations(ApiId=api_id)["Items"]
    integration_id = None
    for integ in integrations:
        if integ.get("IntegrationUri") == func_arn:
            integration_id = integ["IntegrationId"]
            break

    if not integration_id:
        resp = apigw.create_integration(
            ApiId=api_id,
            IntegrationType="AWS_PROXY",
            IntegrationUri=func_arn,
            PayloadFormatVersion="2.0",
            Description="Lambda integration for PDF generation"
        )
        integration_id = resp["IntegrationId"]
        print(f"  - Created integration: {integration_id}")

    # 3. Find or create POST /convert Route
    target_str = f"integrations/{integration_id}"
    routes = apigw.get_routes(ApiId=api_id)["Items"]
    route_exists = any(r.get("RouteKey") == "POST /convert" for r in routes)
    if not route_exists:
        apigw.create_route(
            ApiId=api_id,
            RouteKey="POST /convert",
            Target=target_str
        )
        print("  - Created route: POST /convert")

    # 4. Find or create $default Stage
    stages = apigw.get_stages(ApiId=api_id)["Items"]
    default_stage = any(s.get("StageName") == "$default" for s in stages)
    if not default_stage:
        apigw.create_stage(
            ApiId=api_id,
            StageName="$default",
            AutoDeploy=True
        )
        print("  - Created $default stage with auto-deploy enabled.")

    # 5. Grant API Gateway permission to invoke Lambda
    statement_id = "apigateway-invoke-pdf-converter"
    source_arn = f"arn:aws:execute-api:{region}:{account_id}:{api_id}/*/*/convert"
    try:
        lambda_client.add_permission(
            FunctionName=func_name,
            StatementId=statement_id,
            Action="lambda:InvokeFunction",
            Principal="apigateway.amazonaws.com",
            SourceArn=source_arn
        )
        print("  - Granted Lambda invocation permission to API Gateway.")
    except ClientError as e:
        if e.response["Error"]["Code"] == "ResourceConflictException":
            print("  - Lambda invoke permission already configured.")
        else:
            raise

    endpoint_url = f"https://{api_id}.execute-api.{region}.amazonaws.com/convert"
    print(f"  - API Gateway Live Endpoint: {endpoint_url}")
    return endpoint_url

def update_and_upload_frontend(session, region, frontend_bucket, endpoint_url):
    s3 = session.client("s3", region_name=region)
    print(f"\n[5/6] Updating Frontend Config & Uploading to S3 ({frontend_bucket})...")

    # Update config.js
    config_file = FRONTEND_DIR / "config.js"
    config_content = f"""// Auto-generated configuration by deploy.py
window.APP_CONFIG = {{
  API_ENDPOINT: "{endpoint_url}"
}};
"""
    with open(config_file, "w", encoding="utf-8") as f:
        f.write(config_content)
    print(f"  - Updated {config_file.name} with live endpoint.")

    # Files to upload
    files_to_upload = ["index.html", "style.css", "app.js", "config.js"]
    for fname in files_to_upload:
        fpath = FRONTEND_DIR / fname
        mime_type, _ = mimetypes.guess_type(str(fpath))
        if fname.endswith(".css"):
            mime_type = "text/css"
        elif fname.endswith(".js"):
            mime_type = "application/javascript"
        elif fname.endswith(".html"):
            mime_type = "text/html"

        with open(fpath, "rb") as f:
            s3.put_object(
                Bucket=frontend_bucket,
                Key=fname,
                Body=f.read(),
                ContentType=mime_type or "text/plain",
                CacheControl="no-cache"
            )
        print(f"  - Uploaded {fname} ({mime_type})")

    website_url = f"http://{frontend_bucket}.s3-website-{region}.amazonaws.com"
    return website_url

def verify_live_deployment(endpoint_url):
    print(f"\n[6/6] Verifying Live API Conversion...")
    import urllib.request
    import urllib.error

    payload = json.dumps({
        "text": "Hello AWS Cloud!\nThis is a verification test of the Cloud-Based PDF Document Converter.\nGenerated successfully on AWS Lambda.",
        "filename": "live_verification_test"
    }).encode("utf-8")

    req = urllib.request.Request(
        endpoint_url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            print(f"  [+] Status Code: {resp.status}")
            print(f"  [+] Message: {data.get('message')}")
            print(f"  [+] Generated File: {data.get('filename')}")
            print(f"  [+] Size: {data.get('sizeKb')} KB")
            print(f"  [+] Presigned S3 Download URL: {data.get('downloadUrl')[:70]}...")
            print("  [+] Verification SUCCESSFUL! PDF generation and S3 upload confirmed working.")
            return True
    except urllib.error.HTTPError as err:
        print(f"  [-] HTTP Error during verification: {err.code} - {err.read().decode('utf-8')}")
        return False
    except Exception as e:
        print(f"  [-] Verification test exception: {e}")
        return False

def main():
    print("=" * 70)
    print("  Deploying Cloud-Based PDF Document Converter to AWS")
    print("=" * 70)
    
    session, region, account_id = get_session()
    
    # Check for existing project buckets to reuse
    s3_client = session.client("s3")
    existing_buckets = [b["Name"] for b in s3_client.list_buckets().get("Buckets", [])]
    existing_storage = [b for b in existing_buckets if b.startswith("pdf-storage-")]
    if existing_storage:
        suffix = existing_storage[0].replace("pdf-storage-", "")
        print(f"[*] Reusing existing deployment suffix: {suffix}")
    else:
        suffix = uuid.uuid4().hex[:8]
        print(f"[*] Generated new deployment suffix: {suffix}")

    # Run deployment pipeline
    storage_bucket, frontend_bucket = create_s3_buckets(session, region, suffix)
    role_arn = setup_iam_role(session, account_id, storage_bucket)
    func_arn, func_name = deploy_lambda(session, region, role_arn, storage_bucket)
    endpoint_url = setup_api_gateway(session, region, account_id, func_arn, func_name)
    website_url = update_and_upload_frontend(session, region, frontend_bucket, endpoint_url)
    
    # Verify live
    verify_live_deployment(endpoint_url)

    print("\n" + "=" * 70)
    print("  DEPLOYMENT COMPLETE!")
    print("=" * 70)
    print(f"  Live Frontend Website: {website_url}")
    print(f"  API Gateway Endpoint:  {endpoint_url}")
    print(f"  PDF Storage Bucket:    s3://{storage_bucket}")
    print(f"  Frontend Bucket:       s3://{frontend_bucket}")
    print("=" * 70)

if __name__ == "__main__":
    main()
