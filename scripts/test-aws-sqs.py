#!/usr/bin/env python3
"""
Test script to verify AWS SQS configuration for GEO-Engine
"""

import os
import sys
import boto3
import json
from datetime import datetime

def load_env_file():
    """Load environment variables from .env file"""
    env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
    if not os.path.exists(env_path):
        print("❌ .env file not found!")
        return False
    
    with open(env_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key] = value
    return True

def test_aws_credentials():
    """Test AWS credentials"""
    print("🔑 Testing AWS credentials...")
    
    access_key = os.getenv('AWS_ACCESS_KEY_ID')
    secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
    region = os.getenv('AWS_REGION', 'us-east-1')
    
    if not access_key or not secret_key:
        print("❌ AWS credentials not found in environment")
        return False
    
    print(f"✅ Access Key ID: {access_key[:10]}...")
    print(f"✅ Secret Key: {'*' * 20}")
    print(f"✅ Region: {region}")
    
    try:
        # Test credentials by listing SQS queues
        sqs = boto3.client(
            'sqs',
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region
        )
        
        response = sqs.list_queues()
        print("✅ AWS credentials are valid!")
        return True
        
    except Exception as e:
        print(f"❌ AWS credentials test failed: {e}")
        return False

def test_sqs_queue():
    """Test SQS queue access"""
    print("\n📬 Testing SQS queue...")
    
    queue_url = os.getenv('SQS_QUEUE_URL')
    if not queue_url:
        print("❌ SQS_QUEUE_URL not found in environment")
        return False
    
    print(f"✅ Queue URL: {queue_url}")
    
    try:
        sqs = boto3.client(
            'sqs',
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
            region_name=os.getenv('AWS_REGION', 'us-east-1')
        )
        
        # Test queue attributes
        response = sqs.get_queue_attributes(
            QueueUrl=queue_url,
            AttributeNames=['All']
        )
        
        attributes = response['Attributes']
        print(f"✅ Queue exists and is accessible!")
        print(f"   - Queue Name: {attributes.get('QueueArn', '').split(':')[-1]}")
        print(f"   - Messages Available: {attributes.get('ApproximateNumberOfMessages', '0')}")
        print(f"   - Messages In Flight: {attributes.get('ApproximateNumberOfMessagesNotVisible', '0')}")
        
        return True
        
    except Exception as e:
        print(f"❌ SQS queue test failed: {e}")
        return False

def test_send_receive_message():
    """Test sending and receiving a message"""
    print("\n📤 Testing message send/receive...")
    
    queue_url = os.getenv('SQS_QUEUE_URL')
    
    try:
        sqs = boto3.client(
            'sqs',
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
            region_name=os.getenv('AWS_REGION', 'us-east-1')
        )
        
        # Send test message
        test_message = {
            "job_type": "test",
            "timestamp": datetime.now().isoformat(),
            "message": "GEO-Engine SQS test message"
        }
        
        send_response = sqs.send_message(
            QueueUrl=queue_url,
            MessageBody=json.dumps(test_message)
        )
        
        message_id = send_response['MessageId']
        print(f"✅ Message sent successfully! ID: {message_id}")
        
        # Receive the message
        receive_response = sqs.receive_message(
            QueueUrl=queue_url,
            MaxNumberOfMessages=1,
            WaitTimeSeconds=5
        )
        
        if 'Messages' in receive_response:
            message = receive_response['Messages'][0]
            body = json.loads(message['Body'])
            receipt_handle = message['ReceiptHandle']
            
            print(f"✅ Message received successfully!")
            print(f"   - Message: {body['message']}")
            print(f"   - Timestamp: {body['timestamp']}")
            
            # Delete the test message
            sqs.delete_message(
                QueueUrl=queue_url,
                ReceiptHandle=receipt_handle
            )
            print("✅ Test message cleaned up!")
            
        else:
            print("⚠️  No message received (this might be normal)")
        
        return True
        
    except Exception as e:
        print(f"❌ Message send/receive test failed: {e}")
        return False

def main():
    """Main test function"""
    print("🧪 GEO-Engine AWS SQS Configuration Test")
    print("=" * 50)
    
    # Load environment
    if not load_env_file():
        sys.exit(1)
    
    # Run tests
    tests_passed = 0
    total_tests = 3
    
    if test_aws_credentials():
        tests_passed += 1
    
    if test_sqs_queue():
        tests_passed += 1
    
    if test_send_receive_message():
        tests_passed += 1
    
    # Summary
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! Your SQS setup is working correctly!")
        print("\n✅ You can now run the full GEO-Engine application:")
        print("   scripts\\setup.bat")
        print("   npm run dev")
    else:
        print("❌ Some tests failed. Please check your configuration.")
        print("\n🔧 Common issues:")
        print("   - Check AWS credentials are correct")
        print("   - Verify SQS queue URL is correct")
        print("   - Ensure IAM user has SQS permissions")
    
    return tests_passed == total_tests

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
