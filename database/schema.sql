-- =============================================================================
-- GEO-Engine Database Schema
-- Supabase PostgreSQL Database Setup
-- =============================================================================

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";

-- =============================================================================
-- Custom Types
-- =============================================================================

CREATE TYPE article_status AS ENUM (
    'NOT_STARTED',
    'GENERATING', 
    'PENDING_REVIEW',
    'APPROVED',
    'REJECTED',
    'FAILED'
);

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

-- =============================================================================
-- Core Tables
-- =============================================================================

-- Projects Table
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
    
    -- Constraints
    CONSTRAINT projects_name_user_unique UNIQUE (user_id, name)
);

-- Articles Table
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

-- AI Jobs Table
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
    completed_at TIMESTAMPTZ
);

-- User Preferences Table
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

-- =============================================================================
-- Indexes
-- =============================================================================

-- Projects indexes
CREATE INDEX idx_projects_user_id ON projects(user_id);
CREATE INDEX idx_projects_created_at ON projects(created_at DESC);

-- Articles indexes
CREATE INDEX idx_articles_project_id ON articles(project_id);
CREATE INDEX idx_articles_user_id ON articles(user_id);
CREATE INDEX idx_articles_status ON articles(status);
CREATE INDEX idx_articles_pillar ON articles(pillar);
CREATE INDEX idx_articles_updated_at ON articles(updated_at DESC);
CREATE INDEX idx_articles_project_status ON articles(project_id, status);

-- AI Jobs indexes
CREATE INDEX idx_ai_jobs_user_id ON ai_jobs(user_id);
CREATE INDEX idx_ai_jobs_status ON ai_jobs(status);
CREATE INDEX idx_ai_jobs_article_id ON ai_jobs(article_id);
CREATE INDEX idx_ai_jobs_created_at ON ai_jobs(created_at DESC);

-- =============================================================================
-- Row Level Security (RLS) Policies
-- =============================================================================

-- Enable RLS on all tables
ALTER TABLE projects ENABLE ROW LEVEL SECURITY;
ALTER TABLE articles ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai_jobs ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_preferences ENABLE ROW LEVEL SECURITY;

-- Projects policies
CREATE POLICY "Users can view their own projects" ON projects
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can create their own projects" ON projects
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update their own projects" ON projects
    FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY "Users can delete their own projects" ON projects
    FOR DELETE USING (auth.uid() = user_id);

-- Articles policies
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

-- AI Jobs policies
CREATE POLICY "Users can view their own jobs" ON ai_jobs
    FOR SELECT USING (auth.uid() = user_id);

-- User Preferences policies
CREATE POLICY "Users can manage their own preferences" ON user_preferences
    FOR ALL USING (auth.uid() = user_id);

-- =============================================================================
-- Functions and Triggers
-- =============================================================================

-- Update timestamp trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply update triggers
CREATE TRIGGER update_projects_updated_at 
    BEFORE UPDATE ON projects 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_articles_updated_at 
    BEFORE UPDATE ON articles 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_user_preferences_updated_at 
    BEFORE UPDATE ON user_preferences 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Project statistics function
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

-- Article status change trigger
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

-- =============================================================================
-- Real-time Setup
-- =============================================================================

-- Enable real-time for tables
ALTER PUBLICATION supabase_realtime ADD TABLE articles;
ALTER PUBLICATION supabase_realtime ADD TABLE ai_jobs;

-- =============================================================================
-- Storage Setup
-- =============================================================================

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
