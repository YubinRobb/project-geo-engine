# AI Worker Service Architecture Plan - Imprintly

## Technology Stack
- **Language**: Python 3.11+
- **AI Framework**: LangChain + LangGraph
- **LLM Provider**: OpenAI GPT-4
- **Queue**: AWS SQS
- **Database**: Supabase (PostgreSQL)
- **Deployment**: AWS Lambda or Docker containers
- **Monitoring**: AWS CloudWatch

## Project Structure

```
ai-worker/
├── src/
│   ├── worker/
│   │   ├── __init__.py
│   │   ├── main.py                  # Main worker loop
│   │   ├── processor.py             # Job processing logic
│   │   ├── handlers/
│   │   │   ├── __init__.py
│   │   │   ├── base.py              # Base handler class
│   │   │   ├── draft_generator.py   # Draft generation handler
│   │   │   ├── revision_handler.py  # Revision handler
│   │   │   └── matrix_generator.py  # Article matrix handler
│   │   └── exceptions.py            # Worker-specific exceptions
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── chains/
│   │   │   ├── __init__.py
│   │   │   ├── base.py              # Base chain class
│   │   │   ├── draft_chain.py       # Article draft generation
│   │   │   ├── revision_chain.py    # Article revision
│   │   │   ├── matrix_chain.py      # Article matrix generation
│   │   │   └── title_chain.py       # Title generation
│   │   ├── prompts/
│   │   │   ├── __init__.py
│   │   │   ├── draft_prompts.py     # Draft generation prompts
│   │   │   ├── revision_prompts.py  # Revision prompts
│   │   │   └── matrix_prompts.py    # Matrix generation prompts
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── llm_config.py        # LLM configuration
│   │   │   └── output_schemas.py    # Structured output schemas
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── content_formatter.py # Content formatting utilities
│   │       └── validation.py        # Content validation
│   ├── services/
│   │   ├── __init__.py
│   │   ├── database.py              # Database service
│   │   ├── queue.py                 # SQS queue service
│   │   └── storage.py               # File storage service
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py                # Configuration settings
│   │   ├── logging.py               # Logging configuration
│   │   └── monitoring.py            # Metrics and monitoring
│   └── utils/
│       ├── __init__.py
│       ├── retry.py                 # Retry mechanisms
│       └── rate_limiter.py          # Rate limiting utilities
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_chains/
│   ├── test_handlers/
│   └── test_worker/
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

## Core Worker Architecture

### Main Worker Loop
```python
class AIWorker:
    def __init__(self, config: WorkerConfig):
        self.config = config
        self.queue_service = QueueService(config.sqs_config)
        self.db_service = DatabaseService(config.db_config)
        self.processor = JobProcessor(config.ai_config)
        self.running = False
    
    async def start(self):
        """Start the worker loop"""
        self.running = True
        logger.info("AI Worker started")
        
        while self.running:
            try:
                # Poll for messages from SQS
                messages = await self.queue_service.receive_messages(
                    max_messages=10,
                    wait_time_seconds=20
                )
                
                if messages:
                    await self.process_messages(messages)
                
            except Exception as e:
                logger.error(f"Worker loop error: {e}")
                await asyncio.sleep(5)  # Brief pause before retry
    
    async def process_messages(self, messages: List[SQSMessage]):
        """Process multiple messages concurrently"""
        tasks = [
            self.process_single_message(message)
            for message in messages
        ]
        await asyncio.gather(*tasks, return_exceptions=True)
```

### Job Processor
```python
class JobProcessor:
    def __init__(self, ai_config: AIConfig):
        self.handlers = {
            JobType.GENERATE_DRAFT: DraftGenerationHandler(ai_config),
            JobType.REVISE_ARTICLE: RevisionHandler(ai_config),
            JobType.GENERATE_MATRIX: MatrixGenerationHandler(ai_config),
        }
    
    async def process_job(self, job: Job) -> JobResult:
        """Process a single job based on its type"""
        handler = self.handlers.get(job.type)
        if not handler:
            raise UnsupportedJobTypeError(f"No handler for job type: {job.type}")
        
        try:
            # Update job status to processing
            await self.update_job_status(job.id, JobStatus.PROCESSING)
            
            # Execute the job
            result = await handler.execute(job)
            
            # Update job status to completed
            await self.update_job_status(job.id, JobStatus.COMPLETED)
            
            return result
            
        except Exception as e:
            # Update job status to failed
            await self.update_job_status(job.id, JobStatus.FAILED, str(e))
            raise
```

## AI Chain Implementations

### Draft Generation Chain
```python
class DraftGenerationChain:
    def __init__(self, llm_config: LLMConfig):
        self.llm = ChatOpenAI(
            model=llm_config.model_name,
            temperature=llm_config.temperature,
            max_tokens=llm_config.max_tokens
        )
        self.output_parser = PydanticOutputParser(pydantic_object=ArticleDraft)
    
    async def generate_draft(self, context: DraftContext) -> ArticleDraft:
        """Generate an article draft based on context"""
        
        # Build the prompt
        prompt = ChatPromptTemplate.from_messages([
            ("system", DRAFT_SYSTEM_PROMPT),
            ("human", DRAFT_USER_PROMPT)
        ])
        
        # Create the chain
        chain = prompt | self.llm | self.output_parser
        
        # Execute with retry logic
        result = await self.execute_with_retry(
            chain,
            {
                "project_name": context.project_name,
                "content_pillars": context.content_pillars,
                "article_title": context.article_title,
                "target_audience": context.target_audience,
                "format_instructions": self.output_parser.get_format_instructions()
            }
        )
        
        return result

class ArticleDraft(BaseModel):
    title: str = Field(description="The article title")
    content: str = Field(description="The article content in Markdown format")
    meta_description: str = Field(description="SEO meta description")
    key_points: List[str] = Field(description="Key points covered in the article")
    word_count: int = Field(description="Approximate word count")
```

### Revision Chain
```python
class RevisionChain:
    def __init__(self, llm_config: LLMConfig):
        self.llm = ChatOpenAI(
            model=llm_config.model_name,
            temperature=llm_config.temperature
        )
    
    async def revise_article(self, context: RevisionContext) -> ArticleDraft:
        """Revise an article based on user feedback"""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", REVISION_SYSTEM_PROMPT),
            ("human", REVISION_USER_PROMPT)
        ])
        
        chain = prompt | self.llm | PydanticOutputParser(pydantic_object=ArticleDraft)
        
        result = await self.execute_with_retry(
            chain,
            {
                "original_content": context.original_content,
                "user_feedback": context.user_feedback,
                "article_title": context.article_title,
                "content_pillars": context.content_pillars,
                "format_instructions": self.output_parser.get_format_instructions()
            }
        )
        
        return result
```

### Article Matrix Generation Chain
```python
class MatrixGenerationChain:
    def __init__(self, llm_config: LLMConfig):
        self.llm = ChatOpenAI(model=llm_config.model_name)
    
    async def generate_article_matrix(self, context: MatrixContext) -> ArticleMatrix:
        """Generate a strategic list of article titles"""
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", MATRIX_SYSTEM_PROMPT),
            ("human", MATRIX_USER_PROMPT)
        ])
        
        chain = prompt | self.llm | PydanticOutputParser(pydantic_object=ArticleMatrix)
        
        result = await self.execute_with_retry(
            chain,
            {
                "project_name": context.project_name,
                "content_pillars": context.content_pillars,
                "target_count": context.target_count,
                "target_audience": context.target_audience,
                "format_instructions": self.output_parser.get_format_instructions()
            }
        )
        
        return result

class ArticleMatrix(BaseModel):
    articles: List[ArticleTitle] = Field(description="List of generated article titles")
    
class ArticleTitle(BaseModel):
    title: str = Field(description="The article title")
    pillar: str = Field(description="The content pillar this article belongs to")
    intent: str = Field(description="The search intent this article addresses")
    difficulty: str = Field(description="Estimated difficulty: easy, medium, hard")
    priority: int = Field(description="Priority score 1-10")
```

## Job Handlers

### Base Handler
```python
class BaseJobHandler:
    def __init__(self, ai_config: AIConfig):
        self.ai_config = ai_config
        self.db_service = DatabaseService()
        self.rate_limiter = RateLimiter(ai_config.rate_limit)
    
    async def execute(self, job: Job) -> JobResult:
        """Execute the job - to be implemented by subclasses"""
        raise NotImplementedError
    
    async def update_article_status(self, article_id: str, status: str, content: str = None):
        """Update article status in database"""
        await self.db_service.update_article(
            article_id=article_id,
            status=status,
            draft_content=content
        )
    
    async def execute_with_retry(self, func, *args, **kwargs):
        """Execute function with exponential backoff retry"""
        for attempt in range(self.ai_config.max_retries):
            try:
                await self.rate_limiter.acquire()
                return await func(*args, **kwargs)
            except Exception as e:
                if attempt == self.ai_config.max_retries - 1:
                    raise
                wait_time = 2 ** attempt
                await asyncio.sleep(wait_time)
```

### Draft Generation Handler
```python
class DraftGenerationHandler(BaseJobHandler):
    def __init__(self, ai_config: AIConfig):
        super().__init__(ai_config)
        self.draft_chain = DraftGenerationChain(ai_config.llm_config)
    
    async def execute(self, job: Job) -> JobResult:
        """Generate article draft"""
        article_id = job.data["article_id"]
        
        try:
            # Update status to generating
            await self.update_article_status(article_id, "GENERATING")
            
            # Get article context from database
            article = await self.db_service.get_article(article_id)
            project = await self.db_service.get_project(article.project_id)
            
            # Build context
            context = DraftContext(
                project_name=project.name,
                content_pillars=project.content_pillars,
                article_title=article.title,
                target_audience=project.target_audience
            )
            
            # Generate draft
            draft = await self.draft_chain.generate_draft(context)
            
            # Update article with generated content
            await self.update_article_status(
                article_id,
                "PENDING_REVIEW",
                draft.content
            )
            
            return JobResult(
                success=True,
                data={"article_id": article_id, "word_count": draft.word_count}
            )
            
        except Exception as e:
            await self.update_article_status(article_id, "FAILED")
            raise
```

## Configuration & Monitoring

### Worker Configuration
```python
class WorkerConfig:
    # SQS Configuration
    sqs_queue_url: str
    sqs_region: str = "us-east-1"
    max_messages_per_poll: int = 10
    message_wait_time: int = 20
    
    # AI Configuration
    openai_api_key: str
    model_name: str = "gpt-4"
    temperature: float = 0.7
    max_tokens: int = 4000
    max_retries: int = 3
    rate_limit_per_minute: int = 60
    
    # Database Configuration
    supabase_url: str
    supabase_service_key: str
    
    # Monitoring
    cloudwatch_namespace: str = "GeoEngine/AIWorker"
    log_level: str = "INFO"
```

### Monitoring & Metrics
```python
class WorkerMonitoring:
    def __init__(self, config: WorkerConfig):
        self.cloudwatch = boto3.client('cloudwatch')
        self.namespace = config.cloudwatch_namespace
    
    async def record_job_processed(self, job_type: str, success: bool, duration: float):
        """Record job processing metrics"""
        await self.put_metric("JobsProcessed", 1, {
            "JobType": job_type,
            "Success": str(success)
        })
        
        await self.put_metric("JobDuration", duration, {
            "JobType": job_type
        })
    
    async def record_error(self, error_type: str, job_type: str = None):
        """Record error metrics"""
        dimensions = {"ErrorType": error_type}
        if job_type:
            dimensions["JobType"] = job_type
            
        await self.put_metric("Errors", 1, dimensions)
```

## Error Handling & Resilience

### Retry Mechanisms
```python
class RetryConfig:
    max_attempts: int = 3
    base_delay: float = 1.0
    max_delay: float = 60.0
    exponential_base: float = 2.0
    jitter: bool = True

async def retry_with_backoff(func, config: RetryConfig, *args, **kwargs):
    """Execute function with exponential backoff retry"""
    for attempt in range(config.max_attempts):
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            if attempt == config.max_attempts - 1:
                raise
            
            delay = min(
                config.base_delay * (config.exponential_base ** attempt),
                config.max_delay
            )
            
            if config.jitter:
                delay *= (0.5 + random.random() * 0.5)
            
            await asyncio.sleep(delay)
```

### Dead Letter Queue Handling
```python
class DeadLetterHandler:
    def __init__(self, dlq_url: str):
        self.dlq_url = dlq_url
        self.sqs = boto3.client('sqs')
    
    async def process_failed_jobs(self):
        """Process jobs from dead letter queue for manual review"""
        messages = await self.receive_dlq_messages()
        
        for message in messages:
            try:
                # Log failed job details
                logger.error(f"Failed job in DLQ: {message.body}")
                
                # Optionally attempt reprocessing with different parameters
                # or send to human review queue
                
            except Exception as e:
                logger.error(f"Error processing DLQ message: {e}")
```

This AI worker architecture provides a robust, scalable foundation for processing AI generation jobs with comprehensive error handling, monitoring, and retry mechanisms.
