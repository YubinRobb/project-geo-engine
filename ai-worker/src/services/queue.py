"""
SQS Queue service for the AI Worker
Handles all queue operations using AWS SQS
"""

from typing import List, Dict, Any, Optional
import json
import boto3
import structlog
from botocore.exceptions import ClientError, BotoCoreError

from src.core.config import worker_settings

logger = structlog.get_logger()

class QueueService:
    """Handles SQS queue operations for the AI Worker"""

    def __init__(self):
        """Initialize AWS SQS client"""
        try:
            self.sqs = boto3.client(
                'sqs',
                aws_access_key_id=worker_settings.aws_access_key_id,
                aws_secret_access_key=worker_settings.aws_secret_access_key,
                region_name=worker_settings.aws_region
            )
            self.queue_url = worker_settings.sqs_queue_url
            logger.info(
                "SQS client initialized",
                queue_url=self.queue_url,
                region=worker_settings.aws_region
            )
        except Exception as e:
            logger.error("Failed to initialize SQS client", error=str(e))
            raise

    async def receive_messages(
        self,
        max_messages: int = 10,
        wait_time_seconds: int = 20
    ) -> List[Dict[str, Any]]:
        """Receive messages from SQS queue"""
        try:
            logger.debug(
                "Polling for messages",
                max_messages=max_messages,
                wait_time_seconds=wait_time_seconds,
                queue_url=self.queue_url
            )

            response = self.sqs.receive_message(
                QueueUrl=self.queue_url,
                MaxNumberOfMessages=min(max_messages, 10),  # SQS max is 10
                WaitTimeSeconds=wait_time_seconds,
                MessageAttributeNames=['All'],
                AttributeNames=['All']
            )

            messages = response.get('Messages', [])

            if messages:
                logger.info(f"Received {len(messages)} messages from SQS")
            else:
                logger.debug("No messages received from SQS")

            return messages

        except ClientError as e:
            logger.error(
                "AWS SQS client error",
                error=str(e),
                error_code=e.response.get('Error', {}).get('Code')
            )
            raise
        except BotoCoreError as e:
            logger.error("AWS SQS boto core error", error=str(e))
            raise
        except Exception as e:
            logger.error("Unexpected error receiving messages", error=str(e))
            raise

    async def delete_message(self, receipt_handle: str) -> bool:
        """Delete a message from the queue after successful processing"""
        try:
            logger.debug("Deleting message", receipt_handle=receipt_handle[:20] + "...")

            self.sqs.delete_message(
                QueueUrl=self.queue_url,
                ReceiptHandle=receipt_handle
            )

            logger.debug("Message deleted successfully")
            return True

        except ClientError as e:
            logger.error(
                "Failed to delete message",
                error=str(e),
                error_code=e.response.get('Error', {}).get('Code')
            )
            return False
        except Exception as e:
            logger.error("Unexpected error deleting message", error=str(e))
            return False

    async def send_message(self, message_body: Dict[str, Any], delay_seconds: int = 0) -> Optional[str]:
        """Send a message to the queue"""
        try:
            logger.debug("Sending message to queue", message_type=message_body.get('job_type'))

            response = self.sqs.send_message(
                QueueUrl=self.queue_url,
                MessageBody=json.dumps(message_body),
                DelaySeconds=delay_seconds
            )

            message_id = response.get('MessageId')
            logger.info("Message sent successfully", message_id=message_id)
            return message_id

        except ClientError as e:
            logger.error(
                "Failed to send message",
                error=str(e),
                error_code=e.response.get('Error', {}).get('Code')
            )
            raise
        except Exception as e:
            logger.error("Unexpected error sending message", error=str(e))
            raise
    
    async def delete_message(self, receipt_handle: str):
        """Delete a message from the queue after successful processing"""
        logger.debug("Deleting message", receipt_handle=receipt_handle[:20] + "...")
        # Placeholder - in real implementation, this would delete the message
        pass
    
    async def close(self):
        """Close the queue service connection"""
        logger.debug("Closing queue service")
        pass
