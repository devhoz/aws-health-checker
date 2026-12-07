import boto3
from datetime import datetime

def get_account_id(session):
    sts = session.client('sts')
    identity = sts.get_caller_identity()
    return identity['Account']

def check_s3(session):
    s3 = session.client('s3')
    response = s3.list_buckets()
    buckets = response['Buckets']
    return len(buckets)

def main():
    session = boto3.Session(region_name='us-east-1')
    account_id = get_account_id(session)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    bucket_count = check_s3(session)

    print()
    print("=" * 50)
    print("  AWS ACCOUNT HEALTH REPORT")
    print(f"  Account:    {account_id}")
    print(f"  Region:     us-east-1")
    print(f"  Date:       {timestamp}")
    print(f"  S3 Buckets: {bucket_count}")
    print("=" * 50)

main()