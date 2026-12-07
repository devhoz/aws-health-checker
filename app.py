from flask import Flask, jsonify
import boto3
import json
from datetime import datetime
import uuid

app = Flask(__name__)

try:
    import redis
    cache = redis.Redis(host='localhost', port=6379, socket_timeout=2)
    cache.ping()
    CACHE_ENABLED = True
except:
    CACHE_ENABLED = False

CACHE_TTL = 60

def get_account_id(session):
    sts = session.client('sts')
    identity = sts.get_caller_identity()
    return identity['Account']

def check_s3(session):
    s3 = session.client('s3')
    response = s3.list_buckets()
    buckets = response['Buckets']
    return len(buckets)

def save_to_dynamodb(session, report):
    dynamodb = session.resource('dynamodb')
    table = dynamodb.Table('cloudpulse-health-checks')
    table.put_item(Item=report)

@app.route('/')
def home():
    return jsonify({"status": "running", "message": "CloudPulse Health API"})

@app.route('/health')
def health():
    if CACHE_ENABLED:
        cached = cache.get('health_report')
        if cached:
            data = json.loads(cached)
            data['source'] = 'cache'
            return jsonify(data)

    session = boto3.Session(region_name='us-east-1')
    account_id = get_account_id(session)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    bucket_count = check_s3(session)

    report = {
        "check_id": str(uuid.uuid4()),
        "account_id": account_id,
        "region": "us-east-1",
        "timestamp": timestamp,
        "s3_buckets": bucket_count
    }

    save_to_dynamodb(session, report)

    if CACHE_ENABLED:
        cache.setex('health_report', CACHE_TTL, json.dumps(report))

    report['source'] = 'aws_api'
    return jsonify(report)

@app.route('/history')
def history():
    session = boto3.Session(region_name='us-east-1')
    dynamodb = session.resource('dynamodb')
    table = dynamodb.Table('cloudpulse-health-checks')
    response = table.scan()
    return jsonify(response['Items'])

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

