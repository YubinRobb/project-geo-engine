"""
Imprintly AI Worker Main Entry Point
Handles SQS message processing for AI content generation
"""

import asyncio
import signal
import sys
from typing import Optional
import structlog

from src.core.config import worker_settings
from src.worker.processor import JobProcessor
from src.services.queue import QueueService
from src.services.database import DatabaseService
from src.core.monitoring import WorkerMonitoring

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

class AIWorker:
    """Main AI Worker class for processing content generation jobs"""
    
    def __init__(self):
        self.queue_service = QueueService()
        self.db_service = DatabaseService()
        self.processor = JobProcessor()
        self.monitoring = WorkerMonitoring() if worker_settings.enable_metrics else None
        self.running = False
        self._shutdown_event = asyncio.Event()
        
    async def start(self):
        """Start the worker loop"""
        self.running = True
        logger.info(
            "AI Worker starting",
            worker_id=id(self),
            max_concurrent_jobs=worker_settings.max_concurrent_jobs,
            poll_interval=worker_settings.poll_interval_seconds,
        )
        
        # Setup signal handlers for graceful shutdown
        self._setup_signal_handlers()
        
        try:
            await self._worker_loop()
        except Exception as e:
            logger.error("Worker loop failed", error=str(e), exc_info=True)
            raise
        finally:
            await self._cleanup()
    
    async def _worker_loop(self):
        """Main worker loop that polls for messages and processes them"""
        while self.running and not self._shutdown_event.is_set():
            try:
                # Poll for messages from SQS
                messages = await self.queue_service.receive_messages(
                    max_messages=worker_settings.max_messages_per_poll,
                    wait_time_seconds=worker_settings.poll_interval_seconds
                )
                
                if messages:
                    logger.info(f"Received {len(messages)} messages from queue")
                    await self._process_messages(messages)
                else:
                    logger.debug("No messages received, continuing to poll")
                
                # Check for shutdown signal
                if self._shutdown_event.is_set():
                    logger.info("Shutdown signal received, stopping worker loop")
                    break
                    
            except Exception as e:
                logger.error(
                    "Error in worker loop",
                    error=str(e),
                    exc_info=True
                )
                
                # Record error metric
                if self.monitoring:
                    await self.monitoring.record_error("worker_loop_error")
                
                # Brief pause before retry to avoid tight error loops
                await asyncio.sleep(5)
    
    async def _process_messages(self, messages):
        """Process multiple messages concurrently"""
        # Limit concurrent processing
        semaphore = asyncio.Semaphore(worker_settings.max_concurrent_jobs)
        
        async def process_with_semaphore(message):
            async with semaphore:
                return await self._process_single_message(message)
        
        # Process messages concurrently
        tasks = [
            process_with_semaphore(message)
            for message in messages
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Log results
        successful = sum(1 for result in results if not isinstance(result, Exception))
        failed = len(results) - successful
        
        logger.info(
            "Batch processing completed",
            total_messages=len(messages),
            successful=successful,
            failed=failed
        )
    
    async def _process_single_message(self, message):
        """Process a single SQS message"""
        start_time = asyncio.get_event_loop().time()
        job_type = None
        success = False
        
        try:
            logger.info(
                "Processing message",
                message_id=message.get('MessageId'),
                receipt_handle=message.get('ReceiptHandle')[:20] + "..."
            )
            
            # Process the job
            result = await self.processor.process_message(message)
            job_type = result.get('job_type')
            success = True
            
            # Delete message from queue after successful processing
            await self.queue_service.delete_message(message['ReceiptHandle'])
            
            logger.info(
                "Message processed successfully",
                message_id=message.get('MessageId'),
                job_type=job_type,
                result=result
            )
            
        except Exception as e:
            logger.error(
                "Failed to process message",
                message_id=message.get('MessageId'),
                error=str(e),
                exc_info=True
            )
            
            # Record error metric
            if self.monitoring:
                await self.monitoring.record_error("message_processing_error", job_type)
        
        finally:
            # Record processing metrics
            if self.monitoring:
                duration = asyncio.get_event_loop().time() - start_time
                await self.monitoring.record_job_processed(
                    job_type or "unknown",
                    success,
                    duration
                )
    
    def _setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown"""
        def signal_handler(signum, frame):
            logger.info(f"Received signal {signum}, initiating graceful shutdown")
            self.running = False
            self._shutdown_event.set()
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    async def stop(self):
        """Stop the worker gracefully"""
        logger.info("Stopping AI Worker")
        self.running = False
        self._shutdown_event.set()
    
    async def _cleanup(self):
        """Cleanup resources"""
        logger.info("Cleaning up worker resources")
        
        try:
            await self.queue_service.close()
            await self.db_service.close()
        except Exception as e:
            logger.error("Error during cleanup", error=str(e))

async def main():
    """Main entry point for the AI Worker"""
    logger.info(
        "Starting Imprintly AI Worker",
        version="1.0.0",
        environment=worker_settings.log_level,
        deepseek_model=worker_settings.deepseek_model,
        deepseek_base_url=worker_settings.deepseek_base_url
    )
    
    worker = AIWorker()
    
    try:
        await worker.start()
    except KeyboardInterrupt:
        logger.info("Received keyboard interrupt")
    except Exception as e:
        logger.error("Worker failed", error=str(e), exc_info=True)
        sys.exit(1)
    finally:
        await worker.stop()
        logger.info("AI Worker stopped")

def lambda_handler(event, context):
    """AWS Lambda handler for serverless deployment"""
    logger.info("Lambda function invoked", event=event)
    
    # For Lambda, we process the SQS event directly
    processor = JobProcessor()
    
    try:
        # Process each record in the SQS event
        for record in event.get('Records', []):
            asyncio.run(processor.process_sqs_record(record))
        
        return {
            'statusCode': 200,
            'body': f'Processed {len(event.get("Records", []))} messages'
        }
    except Exception as e:
        logger.error("Lambda processing failed", error=str(e), exc_info=True)
        return {
            'statusCode': 500,
            'body': f'Error: {str(e)}'
        }

if __name__ == "__main__":
    asyncio.run(main())
