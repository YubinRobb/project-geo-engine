# Imprintly AI Worker

A comprehensive AI worker service built with LangChain and DeepSeek API, designed for scalable content generation, article creation, and AI job processing in the Imprintly platform.

## 🚀 Features

- 🤖 **DeepSeek Integration**: Cost-effective AI content generation using DeepSeek API
- 🔧 **Modern Framework**: Built with LangChain 0.2.x for robust AI workflows
- ⚡ **Async Architecture**: Full async/await support for high-performance processing
- 🔒 **Type Safety**: Pydantic-based configuration with comprehensive type validation
- 📊 **Monitoring**: CloudWatch integration for metrics and monitoring
- 🗄️ **Database Integration**: Supabase integration for data persistence
- 📬 **Queue Processing**: AWS SQS integration for job queue management
- 🧪 **Testing**: Comprehensive test suite and examples included
- 🔄 **Rate Limiting**: Built-in rate limiting for API calls
- 📝 **Content Generation**: Article drafts, revisions, content matrices, and title generation
- 🌐 **Domain**: Optimized for imprintly.pro platform

## 🏗️ Architecture

The AI Worker follows a modular architecture:

```
ai-worker/
├── src/
│   ├── worker/           # Core worker logic
│   │   ├── main.py      # Main worker loop
│   │   └── processor.py # Job processing and routing
│   ├── ai/              # AI integration
│   │   └── llm_client.py # DeepSeek client
│   ├── services/        # External services
│   │   ├── database.py  # Supabase integration
│   │   └── queue.py     # AWS SQS integration
│   └── core/            # Core utilities
│       ├── config.py    # Configuration management
│       └── monitoring.py # Metrics and monitoring
```

## 🎯 Supported Job Types

1. **Article Draft Generation** (`generate_draft`)
   - Creates comprehensive article drafts based on content pillars
   - Optimized for AI search and discovery (GEO)

2. **Article Revision** (`revise_article`)
   - Revises existing content based on user feedback
   - Maintains quality and coherence

3. **Content Matrix Generation** (`generate_matrix`)
   - Creates comprehensive content strategies
   - Generates multiple article ideas across content pillars

4. **Title Generation** (`generate_title`)
   - Creates SEO-optimized, engaging article titles
   - Optimized for search engines and AI discovery
   - Tailored for imprintly.pro content strategy

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.11 or higher
- DeepSeek API key
- AWS account (for SQS and CloudWatch)
- Supabase account (for database)

### 2. Automated Installation

Use the deployment script for easy setup:

```bash
# Clone the repository (if not already done)
cd ai-worker

# Run automated deployment
python deploy.py --mode local

# Edit the .env file with your configuration
nano .env

# Run tests to verify setup
python test_ai_worker.py

# Run examples to see it in action
python comprehensive_example.py
```

### 3. Manual Installation

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Unix/Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env
# Edit .env with your configuration
```

## ⚙️ Configuration

Create a `.env` file with the following configuration:

```env
# Database Configuration
SUPABASE_URL=your_supabase_url_here
SUPABASE_SERVICE_KEY=your_supabase_service_key_here

# AWS Configuration
AWS_ACCESS_KEY_ID=your_aws_access_key_here
AWS_SECRET_ACCESS_KEY=your_aws_secret_key_here
AWS_REGION=us-east-1
SQS_QUEUE_URL=your_sqs_queue_url_here

# DeepSeek Configuration
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_TEMPERATURE=0.7
DEEPSEEK_MAX_TOKENS=4000

# Worker Configuration
MAX_CONCURRENT_JOBS=5
JOB_TIMEOUT_SECONDS=300
MAX_RETRIES=3
POLL_INTERVAL_SECONDS=20
MAX_MESSAGES_PER_POLL=10

# Monitoring
CLOUDWATCH_NAMESPACE=GeoEngine/AIWorker
ENABLE_METRICS=true
```

## 🏃‍♂️ Running the Worker

### Local Development

```bash
# Start the worker
python -m src.worker.main

# Or with specific log level
LOG_LEVEL=DEBUG python -m src.worker.main
```

### Docker Deployment

```bash
# Build Docker image
docker build -t geo-engine-ai-worker .

# Run container
docker run --env-file .env geo-engine-ai-worker
```

### AWS Lambda Deployment

The worker can be deployed as AWS Lambda functions for serverless operation:

```bash
# Package for Lambda
zip -r ai-worker-lambda.zip src/ requirements.txt

# Deploy using AWS CLI or Terraform
aws lambda create-function \
  --function-name geo-engine-ai-worker \
  --runtime python3.11 \
  --handler src.worker.main.lambda_handler \
  --zip-file fileb://ai-worker-lambda.zip
```

## 📊 Monitoring and Metrics

The AI Worker provides comprehensive monitoring through CloudWatch:

### Key Metrics

- **JobsProcessed**: Number of jobs processed (by type and success status)
- **JobDuration**: Time taken to process jobs
- **JobSuccess/JobFailure**: Success and failure rates
- **Errors**: Error counts by type
- **MessagesReceived**: SQS message processing metrics
- **TokensUsed**: AI model token usage
- **AIResponseTime**: AI model response times

### Viewing Metrics

```bash
# View metrics in AWS CloudWatch
aws cloudwatch get-metric-statistics \
  --namespace "GeoEngine/AIWorker" \
  --metric-name "JobsProcessed" \
  --start-time 2024-01-01T00:00:00Z \
  --end-time 2024-01-02T00:00:00Z \
  --period 3600 \
  --statistics Sum
```

## 🧪 Testing

### Run Test Suite

```bash
# Run all tests
python test_ai_worker.py

# Run specific test categories
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=src --cov-report=html
```

### Example Usage

```bash
# Run comprehensive examples
python comprehensive_example.py

# Run basic examples
python example_usage.py
```

## 📚 API Usage Examples

### Article Generation

```python
from src.ai.llm_client import DeepSeekClient

client = DeepSeekClient()

# Generate article draft
result = await client.generate_article_draft(
    project_name="Tech Blog",
    content_pillars=["AI Technology", "Software Development"],
    article_title="The Future of AI in Development",
    target_audience="Software developers",
    brand_voice="Technical but accessible"
)

print(f"Generated {result['word_count']} words")
print(f"Content: {result['content']}")
```

### Content Revision

```python
# Revise existing content
revised = await client.revise_article(
    original_content="Original article content...",
    revision_feedback="Add more examples and improve clarity",
    article_title="Article Title",
    content_pillars=["AI Technology"]
)

print(f"Revised content: {revised}")
```

### Job Processing

```python
from src.worker.processor import JobProcessor

processor = JobProcessor()

# Process a job message
message = {
    'Body': json.dumps({
        'job_type': 'generate_draft',
        'job_id': 'job-123',
        'article_id': 'article-456',
        'project_id': 'project-789'
    })
}

result = await processor.process_message(message)
print(f"Job result: {result}")
```

## 🔧 Development

### Project Structure

```
ai-worker/
├── src/
│   ├── worker/
│   │   ├── main.py           # Main worker entry point
│   │   └── processor.py      # Job processing logic
│   ├── ai/
│   │   └── llm_client.py     # DeepSeek API client
│   ├── services/
│   │   ├── database.py       # Supabase integration
│   │   └── queue.py          # AWS SQS integration
│   └── core/
│       ├── config.py         # Configuration management
│       └── monitoring.py     # Metrics and monitoring
├── tests/                    # Test suite
├── requirements.txt          # Python dependencies
├── deploy.py                # Deployment script
├── test_ai_worker.py        # Test runner
└── comprehensive_example.py  # Usage examples
```

### Adding New Job Types

1. Add the job type to `JobType` enum in `processor.py`
2. Implement the handler method in `JobProcessor`
3. Add the handler to the `handlers` dictionary
4. Update tests and documentation

### Code Quality

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Type checking
mypy src/

# Linting
flake8 src/ tests/
```

## 🚀 Deployment Options

### 1. Local Development
- Direct Python execution
- Ideal for development and testing

### 2. Docker Container
- Containerized deployment
- Consistent environment across platforms

### 3. AWS Lambda
- Serverless execution
- Cost-effective for variable workloads

### 4. AWS ECS/Fargate
- Container orchestration
- Scalable for high-volume processing

## 🔍 Troubleshooting

### Common Issues

1. **DeepSeek API Errors**
   ```bash
   # Check API key
   echo $DEEPSEEK_API_KEY

   # Test API connectivity
   curl -H "Authorization: Bearer $DEEPSEEK_API_KEY" \
        https://api.deepseek.com/v1/models
   ```

2. **Database Connection Issues**
   ```bash
   # Verify Supabase credentials
   python -c "from src.services.database import DatabaseService; print('DB OK')"
   ```

3. **SQS Permission Issues**
   ```bash
   # Check AWS credentials
   aws sts get-caller-identity

   # Test SQS access
   aws sqs receive-message --queue-url $SQS_QUEUE_URL
   ```

### Logging

The worker uses structured logging. Set log levels:

```bash
# Debug level
LOG_LEVEL=DEBUG python -m src.worker.main

# Info level (default)
LOG_LEVEL=INFO python -m src.worker.main
```

## 📄 License

This project is part of the GEO-Engine platform. See the main project license for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## 📞 Support

For support and questions:
- Check the troubleshooting section
- Review the examples and tests
- Open an issue in the main GEO-Engine repository

```bash
# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy example environment file
copy .env.example .env  # Windows
# cp .env.example .env  # Linux/Mac

# Edit .env with your API keys
notepad .env  # Windows
# nano .env  # Linux/Mac
```

### 3. Test Setup

```bash
python test_setup.py
```

## Configuration

### DeepSeek API (Recommended)

DeepSeek offers excellent performance at lower costs compared to OpenAI:

```env
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
DEEPSEEK_MODEL=deepseek-chat
```

### OpenAI API (Alternative)

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4
```

### Database Configuration

```env
DATABASE_URL=postgresql://username:password@localhost:5432/geo_engine
SUPABASE_URL=your_supabase_url_here
SUPABASE_KEY=your_supabase_anon_key_here
```

## Usage

### Basic LLM Client Usage

```python
from llm_client import llm_client

# Async usage
messages = [
    {"role": "user", "content": "Hello, how are you?"}
]
response = await llm_client.generate_response(messages)
print(response)

# Sync usage
response = llm_client.generate_response_sync(messages)
print(response)

# With system prompt
response = await llm_client.generate_response(
    messages,
    system_prompt="You are a helpful assistant specialized in geography."
)
```

### Configuration Access

```python
from config import config

print(f"Using {config.preferred_llm_provider} provider")
print(f"Model: {config.llm_config['model']}")
```

## Architecture

### Key Components

- **`config.py`**: Pydantic-based configuration management
- **`llm_client.py`**: Unified LLM client supporting multiple providers
- **`test_setup.py`**: Comprehensive testing and validation
- **`requirements.txt`**: Modern dependency versions

### LangChain vs LangGraph

This project uses both:
- **LangChain**: For basic LLM operations and integrations
- **LangGraph**: For complex multi-agent workflows and state management

LangGraph is the newer, more advanced framework for building sophisticated AI applications with better control flow and state management.

## Dependencies

### Core AI/ML
- `langchain==0.2.16` - LLM framework
- `langchain-openai==0.1.25` - OpenAI integration
- `langchain-community==0.2.16` - Community integrations
- `langgraph==0.1.19` - Advanced workflow management
- `openai==1.54.0` - OpenAI/DeepSeek API client

### Database & Storage
- `supabase==2.8.0` - Supabase integration
- `sqlalchemy==2.0.35` - Database ORM
- `asyncpg==0.29.0` - Async PostgreSQL driver

### Development Tools
- `pytest==7.4.3` - Testing framework
- `black==23.11.0` - Code formatting
- `mypy==1.7.1` - Type checking
- `structlog==23.2.0` - Structured logging

## Testing

Run the test suite to verify your setup:

```bash
python test_setup.py
```

The test suite checks:
- ✅ Dependency availability
- ✅ Configuration loading
- ✅ LLM client initialization
- ✅ Basic LLM response generation (if API keys configured)

## Why DeepSeek?

DeepSeek offers several advantages over OpenAI:

1. **Cost Effective**: Significantly lower API costs
2. **Performance**: Competitive performance on most tasks
3. **Compatibility**: OpenAI-compatible API
4. **No Vendor Lock-in**: Easy to switch between providers

## Next Steps

1. **Configure API Keys**: Set up your DeepSeek or OpenAI API keys
2. **Database Setup**: Configure your PostgreSQL/Supabase connection
3. **AWS Integration**: Set up S3 for file storage (optional)
4. **Custom Workflows**: Build LangGraph workflows for your specific use cases

## Support

For issues or questions:
1. Check the test output: `python test_setup.py`
2. Verify your `.env` configuration
3. Ensure all dependencies are installed: `pip install -r requirements.txt`

## License

This project is part of the GEO-Engine system.
