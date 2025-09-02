# Development Setup & Configuration - GEO-Engine

## Prerequisites
- Node.js 18+ and npm/yarn/pnpm
- Python 3.11+
- Git
- Docker (optional, for local development)
- AWS CLI (for deployment)
- Supabase CLI

## Project Structure Setup

### 1. Initialize Root Project
```bash
# Create project directory
mkdir project-geo-engine
cd project-geo-engine

# Initialize root package.json for workspace management
npm init -y

# Create workspace configuration
cat > package.json << 'EOF'
{
  "name": "geo-engine",
  "version": "1.0.0",
  "private": true,
  "workspaces": [
    "frontend",
    "backend"
  ],
  "scripts": {
    "dev": "concurrently \"npm run dev:frontend\" \"npm run dev:backend\"",
    "dev:frontend": "cd frontend && npm run dev",
    "dev:backend": "cd backend && npm run dev",
    "build": "npm run build:frontend && npm run build:backend",
    "build:frontend": "cd frontend && npm run build",
    "build:backend": "cd backend && npm run build",
    "test": "npm run test:frontend && npm run test:backend",
    "test:frontend": "cd frontend && npm run test",
    "test:backend": "cd backend && npm run test",
    "lint": "npm run lint:frontend && npm run lint:backend",
    "lint:frontend": "cd frontend && npm run lint",
    "lint:backend": "cd backend && npm run lint",
    "setup": "npm run setup:frontend && npm run setup:backend && npm run setup:ai-worker",
    "setup:frontend": "cd frontend && npm install",
    "setup:backend": "cd backend && pip install -r requirements.txt",
    "setup:ai-worker": "cd ai-worker && pip install -r requirements.txt"
  },
  "devDependencies": {
    "concurrently": "^8.2.0"
  }
}
EOF

# Install root dependencies
npm install
```

### 2. Frontend Setup (Next.js)
```bash
# Create frontend directory
mkdir frontend
cd frontend

# Initialize Next.js project
npx create-next-app@latest . --typescript --tailwind --eslint --app --src-dir --import-alias "@/*"

# Install additional dependencies
npm install @supabase/supabase-js @supabase/auth-helpers-nextjs
npm install @tanstack/react-query @tanstack/react-table
npm install zustand
npm install react-hook-form @hookform/resolvers zod
npm install @tiptap/react @tiptap/starter-kit @tiptap/extension-placeholder
npm install lucide-react class-variance-authority clsx tailwind-merge
npm install sonner  # For toast notifications

# Install shadcn/ui
npx shadcn-ui@latest init
npx shadcn-ui@latest add button card input label select textarea dialog table badge progress

# Development dependencies
npm install -D @types/node @types/react @types/react-dom
npm install -D eslint-config-next prettier prettier-plugin-tailwindcss

cd ..
```

### 3. Backend Setup (FastAPI)
```bash
# Create backend directory
mkdir backend
cd backend

# Create Python virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Create requirements.txt
cat > requirements.txt << 'EOF'
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
pydantic-settings==2.1.0
supabase==2.0.0
python-jose[cryptography]==3.3.0
python-multipart==0.0.6
boto3==1.34.0
sqlalchemy==2.0.23
asyncpg==0.29.0
pytest==7.4.3
pytest-asyncio==0.21.1
httpx==0.25.2
python-dotenv==1.0.0
EOF

# Install dependencies
pip install -r requirements.txt

# Create development requirements
cat > requirements-dev.txt << 'EOF'
-r requirements.txt
black==23.11.0
isort==5.12.0
flake8==6.1.0
mypy==1.7.1
pytest-cov==4.1.0
pre-commit==3.6.0
EOF

pip install -r requirements-dev.txt

cd ..
```

### 4. AI Worker Setup
```bash
# Create ai-worker directory
mkdir ai-worker
cd ai-worker

# Create Python virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Create requirements.txt
cat > requirements.txt << 'EOF'
langchain==0.1.0
langchain-openai==0.0.2
langchain-community==0.0.10
langgraph==0.0.20
openai==1.6.1
boto3==1.34.0
supabase==2.0.0
pydantic==2.5.0
asyncio==3.4.3
aiohttp==3.9.1
python-dotenv==1.0.0
structlog==23.2.0
tenacity==8.2.3
EOF

# Install dependencies
pip install -r requirements.txt

cd ..
```

## Configuration Files

### 1. Environment Variables
```bash
# Create .env.example
cat > .env.example << 'EOF'
# Supabase Configuration
NEXT_PUBLIC_SUPABASE_URL=your_supabase_url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key

# Database
DATABASE_URL=your_supabase_database_url

# OpenAI
OPENAI_API_KEY=your_openai_api_key

# AWS Configuration
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
AWS_REGION=us-east-1
SQS_QUEUE_URL=your_sqs_queue_url

# Backend API
API_BASE_URL=http://localhost:8000
NEXTAUTH_SECRET=your_nextauth_secret
NEXTAUTH_URL=http://localhost:3000

# Development
NODE_ENV=development
PYTHON_ENV=development
LOG_LEVEL=DEBUG
EOF

# Copy to actual .env file
cp .env.example .env
```

### 2. Frontend Configuration
```typescript
// frontend/src/lib/config.ts
export const config = {
  supabase: {
    url: process.env.NEXT_PUBLIC_SUPABASE_URL!,
    anonKey: process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!,
  },
  api: {
    baseUrl: process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000',
  },
  app: {
    name: 'GEO-Engine',
    version: '1.0.0',
  },
} as const;
```

```javascript
// frontend/next.config.js
/** @type {import('next').NextConfig} */
const nextConfig = {
  experimental: {
    serverComponentsExternalPackages: ['@supabase/supabase-js'],
  },
  images: {
    domains: ['your-supabase-project.supabase.co'],
  },
  env: {
    CUSTOM_KEY: process.env.CUSTOM_KEY,
  },
}

module.exports = nextConfig
```

### 3. Backend Configuration
```python
# backend/src/core/config.py
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # App
    app_name: str = "GEO-Engine API"
    version: str = "1.0.0"
    debug: bool = False
    
    # Database
    supabase_url: str
    supabase_anon_key: str
    supabase_service_key: str
    database_url: str
    
    # Security
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # AWS
    aws_access_key_id: str
    aws_secret_access_key: str
    aws_region: str = "us-east-1"
    sqs_queue_url: str
    
    # CORS
    backend_cors_origins: List[str] = ["http://localhost:3000"]
    
    # OpenAI
    openai_api_key: str
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
```

### 4. AI Worker Configuration
```python
# ai-worker/src/core/config.py
from pydantic_settings import BaseSettings

class WorkerSettings(BaseSettings):
    # Database
    supabase_url: str
    supabase_service_key: str
    
    # AWS
    aws_access_key_id: str
    aws_secret_access_key: str
    aws_region: str = "us-east-1"
    sqs_queue_url: str
    
    # OpenAI
    openai_api_key: str
    openai_model: str = "gpt-4"
    openai_temperature: float = 0.7
    openai_max_tokens: int = 4000
    
    # Worker
    max_concurrent_jobs: int = 5
    job_timeout_seconds: int = 300
    max_retries: int = 3
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"

worker_settings = WorkerSettings()
```

## Development Scripts

### 1. Database Setup Script
```bash
#!/bin/bash
# scripts/setup-database.sh

echo "Setting up Supabase database..."

# Install Supabase CLI if not present
if ! command -v supabase &> /dev/null; then
    echo "Installing Supabase CLI..."
    npm install -g supabase
fi

# Initialize Supabase project
supabase init

# Start local Supabase (optional for local development)
# supabase start

# Run migrations
echo "Running database migrations..."
supabase db push

echo "Database setup complete!"
```

### 2. Development Start Script
```bash
#!/bin/bash
# scripts/dev.sh

echo "Starting GEO-Engine development environment..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "Error: .env file not found. Please copy .env.example to .env and configure it."
    exit 1
fi

# Start all services concurrently
npm run dev
```

### 3. Test Script
```bash
#!/bin/bash
# scripts/test.sh

echo "Running tests for all components..."

# Frontend tests
echo "Running frontend tests..."
cd frontend && npm run test

# Backend tests
echo "Running backend tests..."
cd ../backend && python -m pytest

# AI Worker tests
echo "Running AI worker tests..."
cd ../ai-worker && python -m pytest

echo "All tests completed!"
```

## Docker Configuration (Optional)

### 1. Frontend Dockerfile
```dockerfile
# frontend/Dockerfile
FROM node:18-alpine AS base

# Install dependencies only when needed
FROM base AS deps
RUN apk add --no-cache libc6-compat
WORKDIR /app

COPY package.json package-lock.json* ./
RUN npm ci

# Rebuild the source code only when needed
FROM base AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .

RUN npm run build

# Production image, copy all the files and run next
FROM base AS runner
WORKDIR /app

ENV NODE_ENV production

RUN addgroup --system --gid 1001 nodejs
RUN adduser --system --uid 1001 nextjs

COPY --from=builder /app/public ./public
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static

USER nextjs

EXPOSE 3000

ENV PORT 3000

CMD ["node", "server.js"]
```

### 2. AI Worker Dockerfile
```dockerfile
# ai-worker/Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src/ ./src/

# Create non-root user
RUN useradd --create-home --shell /bin/bash worker
USER worker

CMD ["python", "-m", "src.worker.main"]
```

### 3. Docker Compose
```yaml
# docker-compose.yml
version: '3.8'

services:
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_SUPABASE_URL=${NEXT_PUBLIC_SUPABASE_URL}
      - NEXT_PUBLIC_SUPABASE_ANON_KEY=${NEXT_PUBLIC_SUPABASE_ANON_KEY}
    depends_on:
      - backend

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - SUPABASE_URL=${SUPABASE_URL}
      - SUPABASE_SERVICE_KEY=${SUPABASE_SERVICE_KEY}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    volumes:
      - ./backend:/app

  ai-worker:
    build: ./ai-worker
    environment:
      - SUPABASE_URL=${SUPABASE_URL}
      - SUPABASE_SERVICE_KEY=${SUPABASE_SERVICE_KEY}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - SQS_QUEUE_URL=${SQS_QUEUE_URL}
    volumes:
      - ./ai-worker:/app
```

## Git Configuration

### 1. .gitignore
```gitignore
# Dependencies
node_modules/
__pycache__/
*.pyc
venv/
env/

# Environment variables
.env
.env.local
.env.production

# Build outputs
.next/
dist/
build/

# Logs
*.log
logs/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Database
*.db
*.sqlite

# Temporary files
*.tmp
*.temp
```

### 2. Pre-commit Hooks
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.4.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files

  - repo: https://github.com/psf/black
    rev: 23.11.0
    hooks:
      - id: black
        files: ^(backend|ai-worker)/

  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort
        files: ^(backend|ai-worker)/

  - repo: https://github.com/pre-commit/mirrors-prettier
    rev: v3.0.3
    hooks:
      - id: prettier
        files: ^frontend/
```

This development setup provides a comprehensive foundation for building the GEO-Engine with proper tooling, configuration, and development workflows.
