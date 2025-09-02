/**
 * API client for backend communication
 */

import { config } from './config'
import { createSupabaseClient } from './supabase'

// API Response types
export interface ApiResponse<T = any> {
  data?: T
  error?: string
  message?: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  per_page: number
  pages: number
  has_next: boolean
  has_prev: boolean
}

// Project types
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

export interface CreateProjectData {
  name: string
  content_pillars: string[]
  total_articles_goal: number
  target_audience?: string
  industry?: string
  brand_voice?: string
}

// Article types
export interface Article {
  id: string
  project_id: string
  user_id: string
  title: string
  pillar: string
  status: 'NOT_STARTED' | 'GENERATING' | 'PENDING_REVIEW' | 'APPROVED' | 'REJECTED' | 'FAILED'
  draft_content?: string
  meta_description?: string
  target_keywords?: string[]
  search_intent?: string
  difficulty_level?: 'easy' | 'medium' | 'hard'
  priority_score?: number
  word_count?: number
  ai_generation_attempts: number
  last_generated_at?: string
  created_at: string
  updated_at: string
}

export interface CreateArticleData {
  project_id: string
  title: string
  pillar: string
  meta_description?: string
  target_keywords?: string[]
  search_intent?: string
  difficulty_level?: 'easy' | 'medium' | 'hard'
  priority_score?: number
}

// AI Job types
export interface AIJob {
  id: string
  user_id: string
  project_id?: string
  article_id?: string
  job_type: 'GENERATE_DRAFT' | 'REVISE_ARTICLE' | 'GENERATE_MATRIX'
  status: 'QUEUED' | 'PROCESSING' | 'COMPLETED' | 'FAILED' | 'CANCELLED'
  input_data?: any
  output_data?: any
  error_message?: string
  attempts: number
  max_attempts: number
  created_at: string
  started_at?: string
  completed_at?: string
}

// API Client class
class ApiClient {
  private baseUrl: string
  private supabase = createSupabaseClient()

  constructor() {
    this.baseUrl = `${config.api.baseUrl}/api/${config.api.version}`
  }

  private async getAuthHeaders(): Promise<HeadersInit> {
    const { data: { session } } = await this.supabase.auth.getSession()
    
    if (!session?.access_token) {
      throw new Error('No authentication token available')
    }

    return {
      'Authorization': `Bearer ${session.access_token}`,
      'Content-Type': 'application/json',
    }
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this.baseUrl}${endpoint}`
    const headers = await this.getAuthHeaders()

    const response = await fetch(url, {
      ...options,
      headers: {
        ...headers,
        ...options.headers,
      },
    })

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}))
      throw new Error(errorData.detail || `HTTP ${response.status}: ${response.statusText}`)
    }

    return response.json()
  }

  // Project API methods
  async getProjects(page = 1, perPage = 10): Promise<PaginatedResponse<ProjectWithStats>> {
    return this.request(`/projects?page=${page}&per_page=${perPage}`)
  }

  async getProject(id: string): Promise<ProjectWithStats> {
    return this.request(`/projects/${id}`)
  }

  async createProject(data: CreateProjectData): Promise<Project> {
    return this.request('/projects', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  }

  async updateProject(id: string, data: Partial<CreateProjectData>): Promise<Project> {
    return this.request(`/projects/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    })
  }

  async deleteProject(id: string): Promise<{ message: string }> {
    return this.request(`/projects/${id}`, {
      method: 'DELETE',
    })
  }

  async getProjectArticles(
    projectId: string,
    page = 1,
    perPage = 20,
    filters: { status?: string; pillar?: string } = {}
  ): Promise<PaginatedResponse<Article>> {
    const params = new URLSearchParams({
      page: page.toString(),
      per_page: perPage.toString(),
      ...filters,
    })
    return this.request(`/projects/${projectId}/articles?${params}`)
  }

  async generateArticleMatrix(projectId: string, data: any): Promise<{ message: string }> {
    return this.request(`/projects/${projectId}/generate-matrix`, {
      method: 'POST',
      body: JSON.stringify(data),
    })
  }

  // Article API methods
  async getArticles(
    page = 1,
    perPage = 20,
    filters: { status?: string; pillar?: string; project_id?: string } = {}
  ): Promise<PaginatedResponse<Article>> {
    const params = new URLSearchParams({
      page: page.toString(),
      per_page: perPage.toString(),
      ...filters,
    })
    return this.request(`/articles?${params}`)
  }

  async getArticle(id: string): Promise<Article> {
    return this.request(`/articles/${id}`)
  }

  async createArticle(data: CreateArticleData): Promise<Article> {
    return this.request('/articles', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  }

  async updateArticle(id: string, data: Partial<Article>): Promise<Article> {
    return this.request(`/articles/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    })
  }

  async deleteArticle(id: string): Promise<{ message: string }> {
    return this.request(`/articles/${id}`, {
      method: 'DELETE',
    })
  }

  async updateArticleStatus(
    id: string,
    status: Article['status'],
    feedback?: string
  ): Promise<Article> {
    return this.request(`/articles/${id}/status`, {
      method: 'PUT',
      body: JSON.stringify({ status, feedback }),
    })
  }

  async generateDrafts(data: {
    article_ids: string[]
    additional_instructions?: string
    tone?: string
    word_count_target?: number
  }): Promise<{ message: string }> {
    return this.request('/articles/generate-drafts', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  }

  async requestRevision(id: string, data: {
    feedback: string
    revision_type?: string
    priority?: string
  }): Promise<{ message: string }> {
    return this.request(`/articles/${id}/request-revision`, {
      method: 'POST',
      body: JSON.stringify(data),
    })
  }

  async exportArticles(data: {
    article_ids?: string[]
    format?: string
    include_metadata?: boolean
  }): Promise<any> {
    return this.request('/articles/export', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  }

  async getArticleStats(): Promise<any> {
    return this.request('/articles/stats/summary')
  }

  // AI Job API methods
  async getAIJobs(
    page = 1,
    perPage = 20,
    filters: { status?: string; job_type?: string; project_id?: string } = {}
  ): Promise<PaginatedResponse<AIJob>> {
    const params = new URLSearchParams({
      page: page.toString(),
      per_page: perPage.toString(),
      ...filters,
    })
    return this.request(`/ai-jobs?${params}`)
  }

  async getAIJob(id: string): Promise<AIJob> {
    return this.request(`/ai-jobs/${id}`)
  }

  async cancelAIJob(id: string): Promise<{ message: string }> {
    return this.request(`/ai-jobs/${id}/cancel`, {
      method: 'POST',
    })
  }

  async retryAIJob(id: string): Promise<{ message: string }> {
    return this.request(`/ai-jobs/${id}/retry`, {
      method: 'POST',
    })
  }

  async getAIJobStats(): Promise<any> {
    return this.request('/ai-jobs/stats/summary')
  }

  // Auth API methods
  async getCurrentUser(): Promise<any> {
    return this.request('/auth/me')
  }

  async verifyToken(): Promise<{ valid: boolean }> {
    return this.request('/auth/verify')
  }
}

// Export singleton instance
export const apiClient = new ApiClient()
export default apiClient
