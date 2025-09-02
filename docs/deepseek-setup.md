# DeepSeek API Configuration Guide

This guide explains how to configure GEO-Engine to use DeepSeek API instead of OpenAI.

## 🔑 Getting DeepSeek API Key

1. Visit [DeepSeek Platform](https://platform.deepseek.com/)
2. Sign up or log in to your account
3. Navigate to API Keys section
4. Create a new API key
5. Copy the API key for configuration

## ⚙️ Environment Configuration

Update your `.env` file with DeepSeek configuration:

```bash
# DeepSeek Configuration
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_TEMPERATURE=0.7
DEEPSEEK_MAX_TOKENS=4000

# Legacy OpenAI compatibility (automatically set)
OPENAI_API_KEY=your_deepseek_api_key_here
OPENAI_BASE_URL=https://api.deepseek.com
```

## 🤖 Available DeepSeek Models

DeepSeek offers several models you can use:

### Chat Models
- `deepseek-chat` - General purpose chat model (recommended)
- `deepseek-coder` - Specialized for code generation

### Model Selection
Update the `DEEPSEEK_MODEL` in your `.env` file:

```bash
# For general content generation (recommended)
DEEPSEEK_MODEL=deepseek-chat

# For code-related content
DEEPSEEK_MODEL=deepseek-coder
```

## 🔧 Configuration Details

### Temperature Settings
- `0.0-0.3`: More focused and deterministic output
- `0.4-0.7`: Balanced creativity and consistency (recommended)
- `0.8-1.0`: More creative and varied output

### Token Limits
- DeepSeek models typically support up to 4000 tokens
- Adjust `DEEPSEEK_MAX_TOKENS` based on your content length needs

### Rate Limiting
- Default: 60 requests per minute
- Adjust `DEEPSEEK_RATE_LIMIT_PER_MINUTE` based on your plan

## 🔄 OpenAI Compatibility

The configuration automatically sets up OpenAI compatibility variables, so:

1. **LangChain** will work seamlessly with DeepSeek
2. **Existing OpenAI-based code** will work without changes
3. **Libraries expecting OpenAI format** will work correctly

## 🧪 Testing the Configuration

After setting up, you can test the configuration:

### 1. Backend Test
```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python -c "
from src.core.config import settings
print(f'DeepSeek API Key: {settings.deepseek_api_key[:10]}...')
print(f'DeepSeek Model: {settings.deepseek_model}')
print(f'DeepSeek Base URL: {settings.deepseek_base_url}')
"
```

### 2. AI Worker Test
```bash
cd ai-worker
source venv/bin/activate  # On Windows: venv\Scripts\activate
python -c "
from src.core.config import worker_settings
print(f'DeepSeek API Key: {worker_settings.deepseek_api_key[:10]}...')
print(f'DeepSeek Model: {worker_settings.deepseek_model}')
"
```

## 🚀 Usage in Code

### LangChain Integration
```python
from langchain_openai import ChatOpenAI
from src.core.config import worker_settings

# This will automatically use DeepSeek API
llm = ChatOpenAI(
    model=worker_settings.deepseek_model,
    temperature=worker_settings.deepseek_temperature,
    max_tokens=worker_settings.deepseek_max_tokens,
    openai_api_key=worker_settings.deepseek_api_key,
    openai_api_base=worker_settings.deepseek_base_url
)
```

### Direct OpenAI Client
```python
import openai
from src.core.config import worker_settings

client = openai.OpenAI(
    api_key=worker_settings.deepseek_api_key,
    base_url=worker_settings.deepseek_base_url
)

response = client.chat.completions.create(
    model=worker_settings.deepseek_model,
    messages=[
        {"role": "user", "content": "Generate a blog post about AI"}
    ],
    temperature=worker_settings.deepseek_temperature,
    max_tokens=worker_settings.deepseek_max_tokens
)
```

## 💰 Cost Considerations

DeepSeek typically offers competitive pricing compared to OpenAI:

- **Input tokens**: Usually lower cost per token
- **Output tokens**: Competitive rates
- **Rate limits**: Check your plan limits

Monitor your usage through the DeepSeek platform dashboard.

## 🔍 Troubleshooting

### Common Issues

1. **Authentication Error**
   - Verify your API key is correct
   - Check if your account has sufficient credits

2. **Model Not Found**
   - Ensure you're using a valid model name
   - Check DeepSeek documentation for available models

3. **Rate Limit Exceeded**
   - Reduce `DEEPSEEK_RATE_LIMIT_PER_MINUTE`
   - Upgrade your DeepSeek plan if needed

4. **Connection Issues**
   - Verify `DEEPSEEK_BASE_URL` is correct
   - Check your internet connection

### Debug Mode
Enable debug logging to troubleshoot issues:

```bash
# In your .env file
LOG_LEVEL=DEBUG
PYTHON_ENV=development
```

## 📚 Additional Resources

- [DeepSeek API Documentation](https://platform.deepseek.com/api-docs/)
- [DeepSeek Model Specifications](https://platform.deepseek.com/models)
- [LangChain OpenAI Integration](https://python.langchain.com/docs/integrations/llms/openai)

## 🔄 Switching Back to OpenAI

If you need to switch back to OpenAI, simply update your `.env`:

```bash
# Comment out DeepSeek config
# DEEPSEEK_API_KEY=...

# Use OpenAI config
OPENAI_API_KEY=your_openai_api_key
OPENAI_BASE_URL=https://api.openai.com/v1
DEEPSEEK_MODEL=gpt-4  # or your preferred OpenAI model
```

The system will automatically fall back to OpenAI configuration.
