# Imprintly: AI-Powered Content Strategy & Generation Platform

A comprehensive platform for creating optimized content strategies with human-in-the-loop AI assistance. Available at **imprintly.pro**.

## 🎯 Project Overview

Imprintly is designed to help marketing teams create effective content strategies by providing:

- **Strategic Content Planning**: Define content pillars and generate comprehensive article matrices
- **AI-Assisted Content Creation**: Generate high-quality article drafts with AI assistance
- **Human-in-the-Loop Workflow**: Review, edit, and approve all AI-generated content
- **Export-Ready Content**: Download approved articles as ready-to-publish packages

## 🏗️ Architecture

The project follows a distributed, event-driven architecture:

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend API   │    │   AI Worker     │
│   (Next.js)     │◄──►│   (FastAPI)     │◄──►│   (Python)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Supabase      │    │   AWS SQS       │    │   OpenAI API    │
│   (Database)    │    │   (Queue)       │    │   (LLM)         │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📁 Project Structure

```
imprintly/
├── frontend/                    # Next.js React application
│   ├── src/
│   │   ├── app/                # App Router pages
│   │   ├── components/         # React components
│   │   ├── lib/               # Utilities and configurations
│   │   └── types/             # TypeScript definitions
│   └── package.json
│
├── backend/                     # FastAPI application
│   ├── src/
│   │   ├── api/               # API endpoints
│   │   ├── models/            # Data models
│   │   ├── services/          # Business logic
│   │   └── core/              # Configuration
│   └── requirements.txt
│
├── ai-worker/                   # AI content generation service
│   ├── src/
│   │   ├── worker/            # Worker logic
│   │   ├── ai/                # LangChain implementations
│   │   └── services/          # External service integrations
│   └── requirements.txt
│
├── database/                    # Database schema and migrations
│   ├── schema.sql
│   └── migrations/
│
├── infrastructure/              # Deployment configurations
│   ├── aws/
│   ├── vercel/
│   └── docker/
│
└── docs/                       # Documentation
    ├── frontend-architecture.md
    ├── backend-architecture.md
    ├── ai-worker-architecture.md
    ├── database-infrastructure.md
    └── development-setup.md
```

## 🚀 Quick Start

### Prerequisites

- Node.js 18+
- Python 3.11+
- Git
- Supabase account
- OpenAI API key
- AWS account (for SQS)

### 1. Clone and Setup

```bash
git clone <repository-url>
cd project-geo-engine

# Install root dependencies
npm install

# Setup all components
npm run setup
```

### 2. Environment Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your configuration
# - Supabase URL and keys
# - DeepSeek API key (or OpenAI if preferred)
# - AWS credentials and SQS queue URL
```

### 3. Database Setup

```bash
# Setup Supabase database
./scripts/setup-database.sh
```

### 4. Start Development

```bash
# Start all services
npm run dev

# Or start individually:
npm run dev:frontend  # http://localhost:3000
npm run dev:backend   # http://localhost:8000
```

## 🛠️ Technology Stack

### Frontend
- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS + shadcn/ui
- **State Management**: Zustand + TanStack Query
- **Authentication**: Supabase Auth
- **Rich Text**: Tiptap Editor

### Backend
- **Framework**: FastAPI
- **Language**: Python 3.11+
- **Database**: Supabase (PostgreSQL)
- **Queue**: AWS SQS
- **Deployment**: Vercel Serverless Functions

### AI Worker
- **Framework**: LangChain + LangGraph
- **LLM**: DeepSeek API (OpenAI compatible)
- **Queue Processing**: AWS SQS
- **Deployment**: AWS Lambda

## 📋 Key Features

### MVP Features (Phase 1)
- ✅ Project setup with content pillars
- ✅ AI-generated article matrix
- ✅ Batch article draft generation
- ✅ Human review and approval workflow
- ✅ Content export functionality

### Planned Features (Future Phases)
- 🔄 WordPress plugin integration
- 🔄 Multi-language support
- 🔄 Performance analytics dashboard
- 🔄 Enterprise roles and permissions

## 🔧 Development

### Available Scripts

```bash
# Development
npm run dev              # Start all services
npm run dev:frontend     # Start frontend only
npm run dev:backend      # Start backend only

# Building
npm run build            # Build all components
npm run build:frontend   # Build frontend
npm run build:backend    # Build backend

# Testing
npm run test             # Run all tests
npm run test:frontend    # Run frontend tests
npm run test:backend     # Run backend tests

# Linting
npm run lint             # Lint all code
npm run lint:frontend    # Lint frontend
npm run lint:backend     # Lint backend
```

### Database Management

```bash
# Run migrations
supabase db push

# Reset database
supabase db reset

# Generate types
supabase gen types typescript --local > types/database.ts
```

## 🚢 Deployment

### Frontend (Vercel)
```bash
# Deploy to Vercel
cd frontend
vercel deploy --prod
```

### Backend (Vercel Functions)
```bash
# Deploy API to Vercel
cd backend
vercel deploy --prod
```

### AI Worker (AWS Lambda)
```bash
# Deploy worker to AWS
cd ai-worker
serverless deploy
```

## 📊 Monitoring

### Application Metrics
- User activity and engagement
- Content generation success rates
- API response times
- Error rates and types

### Infrastructure Metrics
- Database performance
- Queue depth and processing times
- Lambda function execution metrics
- Cost optimization tracking

## 🔒 Security

- **Authentication**: Supabase Auth with JWT tokens
- **Authorization**: Row Level Security (RLS) policies
- **API Security**: Rate limiting and input validation
- **Data Privacy**: Zero data retention with LLM providers
- **Infrastructure**: Serverless architecture reduces attack surface

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Follow TypeScript best practices
- Use conventional commit messages
- Write tests for new features
- Update documentation as needed
- Run linting before committing

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support and questions:

- 📧 Email: support@geo-engine.com
- 📖 Documentation: [docs/](./docs/)
- 🐛 Issues: [GitHub Issues](https://github.com/your-org/project-geo-engine/issues)

## 🗺️ Roadmap

### Phase 1: MVP (Current)
- Core content generation workflow
- Human-in-the-loop review system
- Export functionality

### Phase 2: Integration & Analytics
- WordPress plugin
- Performance dashboard
- Advanced content optimization

### Phase 3: Enterprise Features
- Multi-language support
- Advanced user roles
- Custom AI model integration

### Phase 4: Scale & Optimization
- Advanced analytics
- A/B testing for content
- Enterprise security features

---

Built with ❤️ for modern content teams adapting to the AI-first world.
