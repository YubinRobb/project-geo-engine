/**
 * Supabase client configuration and utilities
 */

import { createClientComponentClient } from '@supabase/auth-helpers-nextjs'
import { createClient } from '@supabase/supabase-js'
import { config } from './config'

// Types for our database
export type Database = {
  public: {
    Tables: {
      projects: {
        Row: {
          id: string
          user_id: string
          name: string
          content_pillars: string[]
          total_articles_goal: number
          target_audience: string | null
          industry: string | null
          brand_voice: string | null
          created_at: string
          updated_at: string
        }
        Insert: {
          id?: string
          user_id: string
          name: string
          content_pillars: string[]
          total_articles_goal: number
          target_audience?: string | null
          industry?: string | null
          brand_voice?: string | null
          created_at?: string
          updated_at?: string
        }
        Update: {
          id?: string
          user_id?: string
          name?: string
          content_pillars?: string[]
          total_articles_goal?: number
          target_audience?: string | null
          industry?: string | null
          brand_voice?: string | null
          created_at?: string
          updated_at?: string
        }
      }
      articles: {
        Row: {
          id: string
          project_id: string
          user_id: string
          title: string
          pillar: string
          status: 'NOT_STARTED' | 'GENERATING' | 'PENDING_REVIEW' | 'APPROVED' | 'REJECTED' | 'FAILED'
          draft_content: string | null
          meta_description: string | null
          target_keywords: string[] | null
          search_intent: string | null
          difficulty_level: 'easy' | 'medium' | 'hard' | null
          priority_score: number | null
          word_count: number | null
          ai_generation_attempts: number
          last_generated_at: string | null
          created_at: string
          updated_at: string
        }
        Insert: {
          id?: string
          project_id: string
          user_id: string
          title: string
          pillar: string
          status?: 'NOT_STARTED' | 'GENERATING' | 'PENDING_REVIEW' | 'APPROVED' | 'REJECTED' | 'FAILED'
          draft_content?: string | null
          meta_description?: string | null
          target_keywords?: string[] | null
          search_intent?: string | null
          difficulty_level?: 'easy' | 'medium' | 'hard' | null
          priority_score?: number | null
          word_count?: number | null
          ai_generation_attempts?: number
          last_generated_at?: string | null
          created_at?: string
          updated_at?: string
        }
        Update: {
          id?: string
          project_id?: string
          user_id?: string
          title?: string
          pillar?: string
          status?: 'NOT_STARTED' | 'GENERATING' | 'PENDING_REVIEW' | 'APPROVED' | 'REJECTED' | 'FAILED'
          draft_content?: string | null
          meta_description?: string | null
          target_keywords?: string[] | null
          search_intent?: string | null
          difficulty_level?: 'easy' | 'medium' | 'hard' | null
          priority_score?: number | null
          word_count?: number | null
          ai_generation_attempts?: number
          last_generated_at?: string | null
          created_at?: string
          updated_at?: string
        }
      }
      ai_jobs: {
        Row: {
          id: string
          user_id: string
          project_id: string | null
          article_id: string | null
          job_type: 'GENERATE_DRAFT' | 'REVISE_ARTICLE' | 'GENERATE_MATRIX'
          status: 'QUEUED' | 'PROCESSING' | 'COMPLETED' | 'FAILED' | 'CANCELLED'
          input_data: any | null
          output_data: any | null
          error_message: string | null
          attempts: number
          max_attempts: number
          created_at: string
          started_at: string | null
          completed_at: string | null
        }
        Insert: {
          id?: string
          user_id: string
          project_id?: string | null
          article_id?: string | null
          job_type: 'GENERATE_DRAFT' | 'REVISE_ARTICLE' | 'GENERATE_MATRIX'
          status?: 'QUEUED' | 'PROCESSING' | 'COMPLETED' | 'FAILED' | 'CANCELLED'
          input_data?: any | null
          output_data?: any | null
          error_message?: string | null
          attempts?: number
          max_attempts?: number
          created_at?: string
          started_at?: string | null
          completed_at?: string | null
        }
        Update: {
          id?: string
          user_id?: string
          project_id?: string | null
          article_id?: string | null
          job_type?: 'GENERATE_DRAFT' | 'REVISE_ARTICLE' | 'GENERATE_MATRIX'
          status?: 'QUEUED' | 'PROCESSING' | 'COMPLETED' | 'FAILED' | 'CANCELLED'
          input_data?: any | null
          output_data?: any | null
          error_message?: string | null
          attempts?: number
          max_attempts?: number
          created_at?: string
          started_at?: string | null
          completed_at?: string | null
        }
      }
      user_preferences: {
        Row: {
          user_id: string
          default_target_audience: string | null
          default_industry: string | null
          default_brand_voice: string | null
          ai_model_preference: string
          content_length_preference: 'short' | 'medium' | 'long'
          notification_preferences: any
          created_at: string
          updated_at: string
        }
        Insert: {
          user_id: string
          default_target_audience?: string | null
          default_industry?: string | null
          default_brand_voice?: string | null
          ai_model_preference?: string
          content_length_preference?: 'short' | 'medium' | 'long'
          notification_preferences?: any
          created_at?: string
          updated_at?: string
        }
        Update: {
          user_id?: string
          default_target_audience?: string | null
          default_industry?: string | null
          default_brand_voice?: string | null
          ai_model_preference?: string
          content_length_preference?: 'short' | 'medium' | 'long'
          notification_preferences?: any
          created_at?: string
          updated_at?: string
        }
      }
    }
  }
}

// Client-side Supabase client
export const createSupabaseClient = () => {
  return createClientComponentClient<Database>()
}

// Admin client for server-side operations (use only in API routes)
export const createSupabaseAdminClient = () => {
  return createClient<Database>(
    config.supabase.url,
    process.env.SUPABASE_SERVICE_ROLE_KEY!,
    {
      auth: {
        autoRefreshToken: false,
        persistSession: false
      }
    }
  )
}
