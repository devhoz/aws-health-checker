from flask import Flask, jsonify
import boto3
from datetime import datetime

app = Flask(__name__)

def get_account_id(session):
    sts = session.client('sts')
    identity = sts.get_caller_identity()
    return identity['Account']

def check_s3(session):
    s3 = session.client('s3')
    response = s3.list_buckets()
    buckets = response['Buckets']
    return len(buckets)

@app.route('/')
def home():
    return jsonify({"status": "running", "message": "CloudPulse Health API"})

@app.route('/health')
def health():
    session = boto3.Session(region_name='us-east-1')
    account_id = get_account_id(session)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    bucket_count = check_s3(session)

    report = {
        "account_id": account_id,
        "region": "us-east-1",
        "timestamp": timestamp,
        "s3_buckets": bucket_count
    }
    return jsonify(report)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

