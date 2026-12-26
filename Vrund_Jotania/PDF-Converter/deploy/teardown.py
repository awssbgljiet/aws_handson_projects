"""
Teardown Script: Deletes all AWS resources created for the Cloud-Based PDF Converter.
"""

import json
import boto3
from botocore.exceptions import ClientError

def empty_and_delete_bucket(s3, bucket_name):
    print(f"Emptying and deleting bucket: {bucket_name}...")
    try:
        # Delete all object versions and objects
        paginator = s3.get_paginator("list_objects_v2")
        for page in paginator.paginate(Bucket=bucket_name):
            if "Contents" in page:
                delete_keys = [{"Key": obj["Key"]} for obj in page["Contents"]]
                s3.delete_objects(Bucket=bucket_name, Delete={"Objects": delete_keys})
        
        s3.delete_bucket(Bucket=bucket_name)
        print(f"Deleted bucket: {bucket_name}")
    except ClientError as e:
        if e.response["Error"]["Code"] in ["NoSuchBucket", "404"]:
            print(f"Bucket {bucket_name} does not exist.")
        else:
            print(f"Error deleting bucket {bucket_name}: {e}")

def teardown():
    session = boto3.Session()
    region = session.region_name or "ap-southeast-2"
    s3 = session.client("s3", region_name=region)
    iam = session.client("iam")
    lambda_client = session.client("lambda", region_name=region)
    apigw = session.client("apigatewayv2", region_name=region)

    print("=== Teardown Cloud-Based PDF Converter Resources ===")

    # 1. Delete API Gateway
    apis = apigw.get_apis()["Items"]
    for api in apis:
        if api.get("Name") == "pdf-converter-api":
            print(f"Deleting API Gateway: {api['ApiId']}...")
            apigw.delete_api(ApiId=api["ApiId"])

    # 2. Delete Lambda Function
    try:
        print("Deleting Lambda function: pdf-converter-function...")
        lambda_client.delete_function(FunctionName="pdf-converter-function")
    except ClientError as e:
        print(f"Lambda function: {e}")

    # 3. Delete IAM Role
    role_name = "pdf-converter-lambda-role"
    try:
        print(f"Deleting IAM policies and role: {role_name}...")
        try:
            iam.delete_role_policy(RoleName=role_name, PolicyName="pdf-converter-s3-access")
        except ClientError:
            pass
        try:
            iam.detach_role_policy(RoleName=role_name, PolicyArn="arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole")
        except ClientError:
            pass
        iam.delete_role(RoleName=role_name)
    except ClientError as e:
        print(f"IAM role: {e}")

    # 4. Find and delete buckets matching pdf-storage-* and pdf-web-*
    resp = s3.list_buckets()
    for b in resp.get("Buckets", []):
        bname = b["Name"]
        if bname.startswith("pdf-storage-") or bname.startswith("pdf-web-"):
            empty_and_delete_bucket(s3, bname)

    print("=== Teardown complete! ===")

if __name__ == "__main__":
    teardown()

