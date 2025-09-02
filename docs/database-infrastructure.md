# Database Schema & Infrastructure Plan - GEO-Engine

## Database Technology
- **Primary Database**: Supabase (PostgreSQL)
- **Authentication**: Supabase Auth
- **Real-time**: Supabase Realtime
- **Storage**: Supabase Storage (for file exports)
- **Queue**: AWS SQS
- **Hosting**: Supabase Cloud

## Database Schema

### Core Tables

#### 1. Projects Table
```sql
CREATE TABLE projects (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    name TEXT NOT NULL CHECK (length(name) > 0 AND length(name) <= 100),
    content_pillars JSONB NOT NULL CHECK (jsonb_array_length(content_pillars) >= 1),
    total_articles_goal INTEGER NOT NULL CHECK (total_articles_goal > 0 AND total_articles_goal <= 1000),
    target_audience TEXT,
    industry TEXT,
    brand_voice TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    
    -- Indexes
    CONSTRAINT projects_name_user_unique UNIQUE (user_id, name)
);

-- Indexes
CREATE INDEX idx_projects_user_id ON projects(user_id);
CREATE INDEX idx_projects_created_at ON projects(created_at DESC);

-- RLS Policies
ALTER TABLE projects ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view their own projects" ON projects
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can create their own projects" ON projects
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update their own projects" ON projects
    FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY "Users can delete their own projects" ON projects
    FOR DELETE USING (auth.uid() = user_id);
```

#### 2. Articles Table
```sql
CREATE TYPE article_status AS ENUM (
    'NOT_STARTED',
    'GENERATING', 
    'PENDING_REVIEW',
    'APPROVED',
    'REJECTED',
    'FAILED'
);

CREATE TABLE articles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    title TEXT NOT NULL CHECK (length(title) > 0 AND length(title) <= 200),
    pillar TEXT NOT NULL CHECK (length(pillar) > 0),
    status article_status DEFAULT 'NOT_STARTED',
    draft_content TEXT,
    meta_description TEXT,
    target_keywords TEXT[],
    search_intent TEXT,
    difficulty_level TEXT CHECK (difficulty_level IN ('easy', 'medium', 'hard')),
    priority_score INTEGER CHECK (priority_score >= 1 AND priority_score <= 10),
    word_count INTEGER,
    ai_generation_attempts INTEGER DEFAULT 0,
    last_generated_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    
    -- Constraints
    CONSTRAINT articles_project_user_match 
        FOREIGN KEY (project_id, user_id) 
        REFERENCES projects(id, user_id) 
        MATCH FULL
);

-- Indexes
CREATE INDEX idx_articles_project_id ON articles(project_id);
CREATE INDEX idx_articles_user_id ON articles(user_id);
CREATE INDEX idx_articles_status ON articles(status);
CREATE INDEX idx_articles_pillar ON articles(pillar);
CREATE INDEX idx_articles_updated_at ON articles(updated_at DESC);
CREATE INDEX idx_articles_project_status ON articles(project_id, status);

-- RLS Policies
ALTER TABLE articles ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view their own articles" ON articles
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can create articles for their projects" ON articles
    FOR INSERT WITH CHECK (
        auth.uid() = user_id AND 
        EXISTS (SELECT 1 FROM projects WHERE id = project_id AND user_id = auth.uid())
    );

CREATE POLICY "Users can update their own articles" ON articles
    FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY "Users can delete their own articles" ON articles
    FOR DELETE USING (auth.uid() = user_id);
```

#### 3. AI Jobs Table (for tracking async operations)
```sql
CREATE TYPE job_status AS ENUM (
    'QUEUED',
    'PROCESSING', 
    'COMPLETED',
    'FAILED',
    'CANCELLED'
);

CREATE TYPE job_type AS ENUM (
    'GENERATE_DRAFT',
    'REVISE_ARTICLE',
    'GENERATE_MATRIX'
);

CREATE TABLE ai_jobs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
    article_id UUID REFERENCES articles(id) ON DELETE CASCADE,
    job_type job_type NOT NULL,
    status job_status DEFAULT 'QUEUED',
    sqs_message_id TEXT,
    input_data JSONB,
    output_data JSONB,
    error_message TEXT,
    attempts INTEGER DEFAULT 0,
    max_attempts INTEGER DEFAULT 3,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    
    -- Constraints
    CONSTRAINT ai_jobs_article_project_match 
        CHECK (
            (article_id IS NULL) OR 
            (project_id IS NOT NULL AND EXISTS (
                SELECT 1 FROM articles 
                WHERE id = article_id AND project_id = ai_jobs.project_id
            ))
        )
);

-- Indexes
CREATE INDEX idx_ai_jobs_user_id ON ai_jobs(user_id);
CREATE INDEX idx_ai_jobs_status ON ai_jobs(status);
CREATE INDEX idx_ai_jobs_article_id ON ai_jobs(article_id);
CREATE INDEX idx_ai_jobs_created_at ON ai_jobs(created_at DESC);

-- RLS Policies
ALTER TABLE ai_jobs ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view their own jobs" ON ai_jobs
    FOR SELECT USING (auth.uid() = user_id);
```

#### 4. User Preferences Table
```sql
CREATE TABLE user_preferences (
    user_id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    default_target_audience TEXT,
    default_industry TEXT,
    default_brand_voice TEXT,
    ai_model_preference TEXT DEFAULT 'gpt-4',
    content_length_preference TEXT DEFAULT 'medium' CHECK (
        content_length_preference IN ('short', 'medium', 'long')
    ),
    notification_preferences JSONB DEFAULT '{"email": true, "in_app": true}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- RLS Policies
ALTER TABLE user_preferences ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can manage their own preferences" ON user_preferences
    FOR ALL USING (auth.uid() = user_id);
```

### Database Functions & Triggers

#### 1. Update Timestamp Trigger
```sql
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply to all tables with updated_at
CREATE TRIGGER update_projects_updated_at 
    BEFORE UPDATE ON projects 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_articles_updated_at 
    BEFORE UPDATE ON articles 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_user_preferences_updated_at 
    BEFORE UPDATE ON user_preferences 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
```

#### 2. Project Statistics Function
```sql
CREATE OR REPLACE FUNCTION get_project_stats(project_uuid UUID)
RETURNS TABLE (
    total_articles BIGINT,
    approved_articles BIGINT,
    pending_review BIGINT,
    generating BIGINT,
    progress_percentage NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COUNT(*) as total_articles,
        COUNT(*) FILTER (WHERE status = 'APPROVED') as approved_articles,
        COUNT(*) FILTER (WHERE status = 'PENDING_REVIEW') as pending_review,
        COUNT(*) FILTER (WHERE status = 'GENERATING') as generating,
        CASE 
            WHEN COUNT(*) > 0 THEN 
                ROUND((COUNT(*) FILTER (WHERE status = 'APPROVED')::NUMERIC / COUNT(*)::NUMERIC) * 100, 2)
            ELSE 0
        END as progress_percentage
    FROM articles 
    WHERE project_id = project_uuid;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;
```

#### 3. Article Status Change Trigger
```sql
CREATE OR REPLACE FUNCTION log_article_status_change()
RETURNS TRIGGER AS $$
BEGIN
    -- Update last_generated_at when status changes to GENERATING
    IF NEW.status = 'GENERATING' AND OLD.status != 'GENERATING' THEN
        NEW.last_generated_at = NOW();
        NEW.ai_generation_attempts = COALESCE(OLD.ai_generation_attempts, 0) + 1;
    END IF;
    
    -- Clear draft_content when status changes to GENERATING
    IF NEW.status = 'GENERATING' THEN
        NEW.draft_content = NULL;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER article_status_change_trigger
    BEFORE UPDATE ON articles
    FOR EACH ROW
    WHEN (OLD.status IS DISTINCT FROM NEW.status)
    EXECUTE FUNCTION log_article_status_change();
```

## AWS Infrastructure

### 1. SQS Queue Configuration
```yaml
# CloudFormation template for SQS setup
AWSTemplateFormatVersion: '2010-09-09'
Description: 'GEO-Engine SQS Infrastructure'

Resources:
  # Main processing queue
  AIJobQueue:
    Type: AWS::SQS::Queue
    Properties:
      QueueName: geo-engine-ai-jobs
      VisibilityTimeoutSeconds: 900  # 15 minutes
      MessageRetentionPeriod: 1209600  # 14 days
      ReceiveMessageWaitTimeSeconds: 20  # Long polling
      RedrivePolicy:
        deadLetterTargetArn: !GetAtt AIJobDLQ.Arn
        maxReceiveCount: 3
      Tags:
        - Key: Project
          Value: GEO-Engine
        - Key: Environment
          Value: Production

  # Dead letter queue for failed jobs
  AIJobDLQ:
    Type: AWS::SQS::Queue
    Properties:
      QueueName: geo-engine-ai-jobs-dlq
      MessageRetentionPeriod: 1209600  # 14 days
      Tags:
        - Key: Project
          Value: GEO-Engine
        - Key: Environment
          Value: Production

  # IAM Role for worker access
  AIWorkerRole:
    Type: AWS::IAM::Role
    Properties:
      RoleName: geo-engine-ai-worker-role
      AssumeRolePolicyDocument:
        Version: '2012-10-17'
        Statement:
          - Effect: Allow
            Principal:
              Service: lambda.amazonaws.com
            Action: sts:AssumeRole
      ManagedPolicyArns:
        - arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
      Policies:
        - PolicyName: SQSAccess
          PolicyDocument:
            Version: '2012-10-17'
            Statement:
              - Effect: Allow
                Action:
                  - sqs:ReceiveMessage
                  - sqs:DeleteMessage
                  - sqs:GetQueueAttributes
                Resource: 
                  - !GetAtt AIJobQueue.Arn
                  - !GetAtt AIJobDLQ.Arn

Outputs:
  QueueURL:
    Description: 'URL of the AI Job Queue'
    Value: !Ref AIJobQueue
    Export:
      Name: !Sub '${AWS::StackName}-QueueURL'
  
  DLQUrl:
    Description: 'URL of the Dead Letter Queue'
    Value: !Ref AIJobDLQ
    Export:
      Name: !Sub '${AWS::StackName}-DLQURL'
```

### 2. Lambda Configuration for AI Worker
```yaml
# serverless.yml for AI Worker deployment
service: geo-engine-ai-worker

provider:
  name: aws
  runtime: python3.11
  region: us-east-1
  timeout: 900  # 15 minutes
  memorySize: 1024
  environment:
    SUPABASE_URL: ${env:SUPABASE_URL}
    SUPABASE_SERVICE_KEY: ${env:SUPABASE_SERVICE_KEY}
    OPENAI_API_KEY: ${env:OPENAI_API_KEY}
    SQS_QUEUE_URL: ${env:SQS_QUEUE_URL}
  iamRoleStatements:
    - Effect: Allow
      Action:
        - sqs:ReceiveMessage
        - sqs:DeleteMessage
        - sqs:GetQueueAttributes
      Resource: ${env:SQS_QUEUE_ARN}

functions:
  aiWorker:
    handler: src.worker.main.lambda_handler
    events:
      - sqs:
          arn: ${env:SQS_QUEUE_ARN}
          batchSize: 10
          maximumBatchingWindowInSeconds: 5
    reservedConcurrency: 10  # Limit concurrent executions

plugins:
  - serverless-python-requirements

custom:
  pythonRequirements:
    dockerizePip: true
    slim: true
```

## Supabase Configuration

### 1. Environment Setup
```sql
-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";

-- Create custom types
CREATE TYPE article_status AS ENUM (
    'NOT_STARTED', 'GENERATING', 'PENDING_REVIEW', 
    'APPROVED', 'REJECTED', 'FAILED'
);

CREATE TYPE job_status AS ENUM (
    'QUEUED', 'PROCESSING', 'COMPLETED', 'FAILED', 'CANCELLED'
);

CREATE TYPE job_type AS ENUM (
    'GENERATE_DRAFT', 'REVISE_ARTICLE', 'GENERATE_MATRIX'
);
```

### 2. Real-time Subscriptions
```sql
-- Enable real-time for articles table
ALTER PUBLICATION supabase_realtime ADD TABLE articles;
ALTER PUBLICATION supabase_realtime ADD TABLE ai_jobs;

-- Create real-time policies
CREATE POLICY "Enable real-time for users' articles" ON articles
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Enable real-time for users' jobs" ON ai_jobs
    FOR SELECT USING (auth.uid() = user_id);
```

### 3. Storage Buckets
```sql
-- Create storage bucket for exports
INSERT INTO storage.buckets (id, name, public) 
VALUES ('exports', 'exports', false);

-- Storage policies
CREATE POLICY "Users can upload their own exports" ON storage.objects
    FOR INSERT WITH CHECK (
        bucket_id = 'exports' AND 
        auth.uid()::text = (storage.foldername(name))[1]
    );

CREATE POLICY "Users can download their own exports" ON storage.objects
    FOR SELECT USING (
        bucket_id = 'exports' AND 
        auth.uid()::text = (storage.foldername(name))[1]
    );
```

## Monitoring & Analytics

### 1. Database Monitoring
```sql
-- Create monitoring views
CREATE VIEW project_analytics AS
SELECT 
    p.id,
    p.name,
    p.user_id,
    COUNT(a.id) as total_articles,
    COUNT(a.id) FILTER (WHERE a.status = 'APPROVED') as approved_articles,
    AVG(a.word_count) FILTER (WHERE a.word_count IS NOT NULL) as avg_word_count,
    p.created_at,
    MAX(a.updated_at) as last_activity
FROM projects p
LEFT JOIN articles a ON p.id = a.project_id
GROUP BY p.id, p.name, p.user_id, p.created_at;

-- Performance monitoring
CREATE VIEW slow_queries AS
SELECT 
    query,
    calls,
    total_time,
    mean_time,
    rows
FROM pg_stat_statements
WHERE mean_time > 100  -- Queries taking more than 100ms on average
ORDER BY mean_time DESC;
```

### 2. Application Metrics
```python
# Metrics collection for monitoring
class DatabaseMetrics:
    @staticmethod
    async def collect_metrics():
        return {
            "active_projects": await count_active_projects(),
            "articles_generated_today": await count_articles_generated_today(),
            "average_generation_time": await get_avg_generation_time(),
            "error_rate": await get_error_rate(),
            "queue_depth": await get_queue_depth()
        }
```

This database and infrastructure design provides a robust, scalable foundation for the GEO-Engine with proper security, monitoring, and performance optimization.
