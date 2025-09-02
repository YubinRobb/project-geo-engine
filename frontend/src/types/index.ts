// =============================================================================
// Core Type Definitions for GEO-Engine Frontend
// =============================================================================

export type ArticleStatus = 
  | 'NOT_STARTED'
  | 'GENERATING'
  | 'PENDING_REVIEW'
  | 'APPROVED'
  | 'REJECTED'
  | 'FAILED'

export type JobStatus = 
  | 'QUEUED'
  | 'PROCESSING'
  | 'COMPLETED'
  | 'FAILED'
  | 'CANCELLED'

export type JobType = 
  | 'GENERATE_DRAFT'
  | 'REVISE_ARTICLE'
  | 'GENERATE_MATRIX'

export type ContentLength = 'short' | 'medium' | 'long'
export type DifficultyLevel = 'easy' | 'medium' | 'hard'

// =============================================================================
// User Types
// =============================================================================

export interface User {
  id: string
  email: string
  created_at: string
  updated_at: string
}

export interface UserPreferences {
  user_id: string
  default_target_audience?: string
  default_industry?: string
  default_brand_voice?: string
  ai_model_preference: string
  content_length_preference: ContentLength
  notification_preferences: {
    email: boolean
    in_app: boolean
  }
  created_at: string
  updated_at: string
}

// =============================================================================
// Project Types
// =============================================================================

export interface Project {
  id: string
  user_id: string
  name: string
  content_pillars: string[]
  total_articles_goal: number
  target_audience?: string
  industry?: string
  brand_voice?: string
  created_at: string
  updated_at: string
}

export interface ProjectWithStats extends Project {
  total_articles: number
  approved_articles: number
  pending_review: number
  generating: number
  progress_percentage: number
}

export interface CreateProjectRequest {
  name: string
  content_pillars: string[]
  total_articles_goal: number
  target_audience?: string
  industry?: string
  brand_voice?: string
}

export interface UpdateProjectRequest {
  name?: string
  content_pillars?: string[]
  total_articles_goal?: number
  target_audience?: string
  industry?: string
  brand_voice?: string
}

// =============================================================================
// Article Types
// =============================================================================

export interface Article {
  id: string
  project_id: string
  user_id: string
  title: string
  pillar: string
  status: ArticleStatus
  draft_content?: string
  meta_description?: string
  target_keywords?: string[]
  search_intent?: string
  difficulty_level?: DifficultyLevel
  priority_score?: number
  word_count?: number
  ai_generation_attempts: number
  last_generated_at?: string
  created_at: string
  updated_at: string
}

export interface CreateArticleRequest {
  project_id: string
  title: string
  pillar: string
  search_intent?: string
  difficulty_level?: DifficultyLevel
  priority_score?: number
}

export interface UpdateArticleRequest {
  title?: string
  draft_content?: string
  meta_description?: string
  target_keywords?: string[]
  search_intent?: string
  difficulty_level?: DifficultyLevel
  priority_score?: number
}

export interface UpdateArticleStatusRequest {
  status: ArticleStatus
}

export interface GenerateDraftsRequest {
  article_ids: string[]
}

export interface RevisionRequest {
  feedback: string
}

// =============================================================================
// AI Job Types
// =============================================================================

export interface AIJob {
  id: string
  user_id: string
  project_id?: string
  article_id?: string
  job_type: JobType
  status: JobStatus
  sqs_message_id?: string
  input_data?: Record<string, any>
  output_data?: Record<string, any>
  error_message?: string
  attempts: number
  max_attempts: number
  created_at: string
  started_at?: string
  completed_at?: string
}

// =============================================================================
// API Response Types
// =============================================================================

export interface ApiResponse<T = any> {
  data?: T
  message?: string
  error?: string
  timestamp: number
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  per_page: number
  total_pages: number
}

export interface ProjectListResponse extends PaginatedResponse<ProjectWithStats> {}
export interface ArticleListResponse extends PaginatedResponse<Article> {}

// =============================================================================
// UI State Types
// =============================================================================

export interface FilterState {
  status?: ArticleStatus
  pillar?: string
  search?: string
  difficulty?: DifficultyLevel
}

export interface SortState {
  field: string
  direction: 'asc' | 'desc'
}

export interface TableState {
  filters: FilterState
  sort: SortState
  pagination: {
    page: number
    per_page: number
  }
  selectedRows: string[]
}

// =============================================================================
// Form Types
// =============================================================================

export interface LoginFormData {
  email: string
  password: string
}

export interface SignupFormData {
  email: string
  password: string
  confirmPassword: string
}

export interface ProjectFormData {
  name: string
  content_pillars: string[]
  total_articles_goal: number
  target_audience: string
  industry: string
  brand_voice: string
}

export interface ArticleFormData {
  title: string
  pillar: string
  search_intent: string
  difficulty_level: DifficultyLevel
  priority_score: number
}

// =============================================================================
// Component Props Types
// =============================================================================

export interface BaseComponentProps {
  className?: string
  children?: React.ReactNode
}

export interface StatusBadgeProps extends BaseComponentProps {
  status: ArticleStatus
  size?: 'sm' | 'md' | 'lg'
}

export interface ProgressBarProps extends BaseComponentProps {
  value: number
  max: number
  showLabel?: boolean
}

// =============================================================================
// Error Types
// =============================================================================

export interface ApiError {
  message: string
  type: string
  status_code: number
  timestamp: number
}

export interface ValidationError {
  field: string
  message: string
}

// =============================================================================
// Export Types
// =============================================================================

export interface ExportOptions {
  format: 'docx' | 'pdf' | 'markdown'
  include_metadata: boolean
  include_drafts: boolean
}

export interface ExportResult {
  download_url: string
  filename: string
  size: number
  expires_at: string
}
