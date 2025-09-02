"""
Monitoring and metrics collection for the AI Worker
Provides comprehensive monitoring with CloudWatch integration
"""

import time
from typing import Optional, Dict, Any
import structlog
import boto3
from datetime import datetime
from botocore.exceptions import ClientError

from src.core.config import worker_settings

logger = structlog.get_logger()

class WorkerMonitoring:
    """Handles metrics collection and monitoring for the AI Worker"""

    def __init__(self):
        self.metrics = {}
        self.cloudwatch = None

        # Initialize CloudWatch client if metrics are enabled
        if worker_settings.enable_metrics:
            try:
                self.cloudwatch = boto3.client(
                    'cloudwatch',
                    aws_access_key_id=worker_settings.aws_access_key_id,
                    aws_secret_access_key=worker_settings.aws_secret_access_key,
                    region_name=worker_settings.aws_region
                )
                logger.info("CloudWatch monitoring initialized")
            except Exception as e:
                logger.warning("Failed to initialize CloudWatch", error=str(e))

    async def record_job_processed(self, job_type: str, success: bool, duration: float):
        """Record job processing metrics"""
        logger.info(
            "Job processed",
            job_type=job_type,
            success=success,
            duration=duration
        )

        # Send metrics to CloudWatch
        if self.cloudwatch:
            try:
                # Record job completion metric
                await self._put_metric(
                    'JobsProcessed',
                    1,
                    'Count',
                    dimensions=[
                        {'Name': 'JobType', 'Value': job_type},
                        {'Name': 'Success', 'Value': str(success)}
                    ]
                )

                # Record processing duration
                await self._put_metric(
                    'JobDuration',
                    duration,
                    'Seconds',
                    dimensions=[{'Name': 'JobType', 'Value': job_type}]
                )

                # Record success/failure rate
                metric_name = 'JobSuccess' if success else 'JobFailure'
                await self._put_metric(
                    metric_name,
                    1,
                    'Count',
                    dimensions=[{'Name': 'JobType', 'Value': job_type}]
                )

            except Exception as e:
                logger.warning("Failed to send metrics to CloudWatch", error=str(e))

    async def record_error(self, error_type: str, job_type: Optional[str] = None):
        """Record error metrics"""
        logger.error(
            "Error recorded",
            error_type=error_type,
            job_type=job_type
        )

        # Send error metrics to CloudWatch
        if self.cloudwatch:
            try:
                dimensions = [{'Name': 'ErrorType', 'Value': error_type}]
                if job_type:
                    dimensions.append({'Name': 'JobType', 'Value': job_type})

                await self._put_metric(
                    'Errors',
                    1,
                    'Count',
                    dimensions=dimensions
                )

            except Exception as e:
                logger.warning("Failed to send error metrics to CloudWatch", error=str(e))

    async def record_queue_metrics(self, messages_received: int, queue_empty: bool):
        """Record queue-related metrics"""
        if self.cloudwatch:
            try:
                # Record messages received
                await self._put_metric(
                    'MessagesReceived',
                    messages_received,
                    'Count'
                )

                # Record queue status
                await self._put_metric(
                    'QueueEmpty',
                    1 if queue_empty else 0,
                    'Count'
                )

            except Exception as e:
                logger.warning("Failed to send queue metrics to CloudWatch", error=str(e))

    async def record_ai_metrics(self, model_used: str, tokens_used: int, response_time: float):
        """Record AI model usage metrics"""
        if self.cloudwatch:
            try:
                # Record tokens used
                await self._put_metric(
                    'TokensUsed',
                    tokens_used,
                    'Count',
                    dimensions=[{'Name': 'Model', 'Value': model_used}]
                )

                # Record AI response time
                await self._put_metric(
                    'AIResponseTime',
                    response_time,
                    'Seconds',
                    dimensions=[{'Name': 'Model', 'Value': model_used}]
                )

            except Exception as e:
                logger.warning("Failed to send AI metrics to CloudWatch", error=str(e))

    async def _put_metric(self, metric_name: str, value: float, unit: str, dimensions: Optional[list] = None):
        """Put a metric to CloudWatch"""
        try:
            metric_data = {
                'MetricName': metric_name,
                'Value': value,
                'Unit': unit,
                'Timestamp': datetime.utcnow()
            }

            if dimensions:
                metric_data['Dimensions'] = dimensions

            self.cloudwatch.put_metric_data(
                Namespace=worker_settings.cloudwatch_namespace,
                MetricData=[metric_data]
            )

        except ClientError as e:
            logger.warning("CloudWatch put_metric_data failed", error=str(e))
            raise
