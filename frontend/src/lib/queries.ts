/**
 * React Query hooks for data fetching
 */

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiClient, Project, ProjectWithStats, Article, AIJob, CreateProjectData, CreateArticleData } from './api'
import { useNotificationsStore } from './store'

// Query Keys
export const queryKeys = {
  projects: ['projects'] as const,
  project: (id: string) => ['projects', id] as const,
  projectArticles: (id: string) => ['projects', id, 'articles'] as const,
  articles: ['articles'] as const,
  article: (id: string) => ['articles', id] as const,
  aiJobs: ['ai-jobs'] as const,
  aiJob: (id: string) => ['ai-jobs', id] as const,
  articleStats: ['articles', 'stats'] as const,
  aiJobStats: ['ai-jobs', 'stats'] as const,
  user: ['user'] as const,
}

// Projects Queries
export function useProjects(page = 1, perPage = 10) {
  return useQuery({
    queryKey: [...queryKeys.projects, page, perPage],
    queryFn: () => apiClient.getProjects(page, perPage),
    staleTime: 5 * 60 * 1000, // 5 minutes
  })
}

export function useProject(id: string) {
  return useQuery({
    queryKey: queryKeys.project(id),
    queryFn: () => apiClient.getProject(id),
    enabled: !!id,
    staleTime: 5 * 60 * 1000,
  })
}

export function useProjectArticles(
  projectId: string,
  page = 1,
  perPage = 20,
  filters: { status?: string; pillar?: string } = {}
) {
  return useQuery({
    queryKey: [...queryKeys.projectArticles(projectId), page, perPage, filters],
    queryFn: () => apiClient.getProjectArticles(projectId, page, perPage, filters),
    enabled: !!projectId,
    staleTime: 2 * 60 * 1000, // 2 minutes
  })
}

// Articles Queries
export function useArticles(
  page = 1,
  perPage = 20,
  filters: { status?: string; pillar?: string; project_id?: string } = {}
) {
  return useQuery({
    queryKey: [...queryKeys.articles, page, perPage, filters],
    queryFn: () => apiClient.getArticles(page, perPage, filters),
    staleTime: 2 * 60 * 1000,
  })
}

export function useArticle(id: string) {
  return useQuery({
    queryKey: queryKeys.article(id),
    queryFn: () => apiClient.getArticle(id),
    enabled: !!id,
    staleTime: 2 * 60 * 1000,
  })
}

export function useArticleStats() {
  return useQuery({
    queryKey: queryKeys.articleStats,
    queryFn: () => apiClient.getArticleStats(),
    staleTime: 5 * 60 * 1000,
  })
}

// AI Jobs Queries
export function useAIJobs(
  page = 1,
  perPage = 20,
  filters: { status?: string; job_type?: string; project_id?: string } = {}
) {
  return useQuery({
    queryKey: [...queryKeys.aiJobs, page, perPage, filters],
    queryFn: () => apiClient.getAIJobs(page, perPage, filters),
    staleTime: 30 * 1000, // 30 seconds (more frequent updates for jobs)
  })
}

export function useAIJob(id: string) {
  return useQuery({
    queryKey: queryKeys.aiJob(id),
    queryFn: () => apiClient.getAIJob(id),
    enabled: !!id,
    staleTime: 30 * 1000,
  })
}

export function useAIJobStats() {
  return useQuery({
    queryKey: queryKeys.aiJobStats,
    queryFn: () => apiClient.getAIJobStats(),
    staleTime: 60 * 1000, // 1 minute
  })
}

// User Query
export function useCurrentUser() {
  return useQuery({
    queryKey: queryKeys.user,
    queryFn: () => apiClient.getCurrentUser(),
    staleTime: 10 * 60 * 1000, // 10 minutes
  })
}

// Mutations
export function useCreateProject() {
  const queryClient = useQueryClient()
  const addNotification = useNotificationsStore((state) => state.addNotification)

  return useMutation({
    mutationFn: (data: CreateProjectData) => apiClient.createProject(data),
    onSuccess: (newProject) => {
      queryClient.invalidateQueries({ queryKey: queryKeys.projects })
      addNotification({
        type: 'success',
        title: 'Project created',
        message: `"${newProject.name}" has been created successfully.`,
      })
    },
    onError: (error: Error) => {
      addNotification({
        type: 'error',
        title: 'Failed to create project',
        message: error.message,
      })
    },
  })
}

export function useUpdateProject() {
  const queryClient = useQueryClient()
  const addNotification = useNotificationsStore((state) => state.addNotification)

  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<CreateProjectData> }) =>
      apiClient.updateProject(id, data),
    onSuccess: (updatedProject) => {
      queryClient.invalidateQueries({ queryKey: queryKeys.projects })
      queryClient.invalidateQueries({ queryKey: queryKeys.project(updatedProject.id) })
      addNotification({
        type: 'success',
        title: 'Project updated',
        message: `"${updatedProject.name}" has been updated successfully.`,
      })
    },
    onError: (error: Error) => {
      addNotification({
        type: 'error',
        title: 'Failed to update project',
        message: error.message,
      })
    },
  })
}

export function useDeleteProject() {
  const queryClient = useQueryClient()
  const addNotification = useNotificationsStore((state) => state.addNotification)

  return useMutation({
    mutationFn: (id: string) => apiClient.deleteProject(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.projects })
      addNotification({
        type: 'success',
        title: 'Project deleted',
        message: 'Project has been deleted successfully.',
      })
    },
    onError: (error: Error) => {
      addNotification({
        type: 'error',
        title: 'Failed to delete project',
        message: error.message,
      })
    },
  })
}

export function useCreateArticle() {
  const queryClient = useQueryClient()
  const addNotification = useNotificationsStore((state) => state.addNotification)

  return useMutation({
    mutationFn: (data: CreateArticleData) => apiClient.createArticle(data),
    onSuccess: (newArticle) => {
      queryClient.invalidateQueries({ queryKey: queryKeys.articles })
      queryClient.invalidateQueries({ queryKey: queryKeys.projectArticles(newArticle.project_id) })
      addNotification({
        type: 'success',
        title: 'Article created',
        message: `"${newArticle.title}" has been created successfully.`,
      })
    },
    onError: (error: Error) => {
      addNotification({
        type: 'error',
        title: 'Failed to create article',
        message: error.message,
      })
    },
  })
}

export function useUpdateArticle() {
  const queryClient = useQueryClient()
  const addNotification = useNotificationsStore((state) => state.addNotification)

  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<Article> }) =>
      apiClient.updateArticle(id, data),
    onSuccess: (updatedArticle) => {
      queryClient.invalidateQueries({ queryKey: queryKeys.articles })
      queryClient.invalidateQueries({ queryKey: queryKeys.article(updatedArticle.id) })
      queryClient.invalidateQueries({ queryKey: queryKeys.projectArticles(updatedArticle.project_id) })
      addNotification({
        type: 'success',
        title: 'Article updated',
        message: `"${updatedArticle.title}" has been updated successfully.`,
      })
    },
    onError: (error: Error) => {
      addNotification({
        type: 'error',
        title: 'Failed to update article',
        message: error.message,
      })
    },
  })
}

export function useUpdateArticleStatus() {
  const queryClient = useQueryClient()
  const addNotification = useNotificationsStore((state) => state.addNotification)

  return useMutation({
    mutationFn: ({ id, status, feedback }: { id: string; status: Article['status']; feedback?: string }) =>
      apiClient.updateArticleStatus(id, status, feedback),
    onSuccess: (updatedArticle) => {
      queryClient.invalidateQueries({ queryKey: queryKeys.articles })
      queryClient.invalidateQueries({ queryKey: queryKeys.article(updatedArticle.id) })
      queryClient.invalidateQueries({ queryKey: queryKeys.projectArticles(updatedArticle.project_id) })
      addNotification({
        type: 'success',
        title: 'Article status updated',
        message: `Article status changed to ${updatedArticle.status.toLowerCase().replace('_', ' ')}.`,
      })
    },
    onError: (error: Error) => {
      addNotification({
        type: 'error',
        title: 'Failed to update article status',
        message: error.message,
      })
    },
  })
}

export function useGenerateDrafts() {
  const queryClient = useQueryClient()
  const addNotification = useNotificationsStore((state) => state.addNotification)

  return useMutation({
    mutationFn: (data: {
      article_ids: string[]
      additional_instructions?: string
      tone?: string
      word_count_target?: number
    }) => apiClient.generateDrafts(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.articles })
      queryClient.invalidateQueries({ queryKey: queryKeys.aiJobs })
      addNotification({
        type: 'success',
        title: 'Draft generation started',
        message: 'AI draft generation has been queued for the selected articles.',
      })
    },
    onError: (error: Error) => {
      addNotification({
        type: 'error',
        title: 'Failed to generate drafts',
        message: error.message,
      })
    },
  })
}
