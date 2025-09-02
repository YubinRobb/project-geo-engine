/**
 * Global state management with Zustand
 */

import { create } from 'zustand'
import { devtools, persist } from 'zustand/middleware'
import { Project, ProjectWithStats, Article, AIJob } from './api'

// UI State Store
interface UIState {
  sidebarOpen: boolean
  theme: 'light' | 'dark' | 'system'
  setSidebarOpen: (open: boolean) => void
  setTheme: (theme: 'light' | 'dark' | 'system') => void
}

export const useUIStore = create<UIState>()(
  devtools(
    persist(
      (set) => ({
        sidebarOpen: true,
        theme: 'system',
        setSidebarOpen: (open) => set({ sidebarOpen: open }),
        setTheme: (theme) => set({ theme }),
      }),
      {
        name: 'geo-engine-ui',
        partialize: (state) => ({ theme: state.theme }),
      }
    )
  )
)

// Projects State Store
interface ProjectsState {
  projects: ProjectWithStats[]
  currentProject: ProjectWithStats | null
  loading: boolean
  error: string | null
  setProjects: (projects: ProjectWithStats[]) => void
  setCurrentProject: (project: ProjectWithStats | null) => void
  addProject: (project: ProjectWithStats) => void
  updateProject: (id: string, updates: Partial<ProjectWithStats>) => void
  removeProject: (id: string) => void
  setLoading: (loading: boolean) => void
  setError: (error: string | null) => void
}

export const useProjectsStore = create<ProjectsState>()(
  devtools((set, get) => ({
    projects: [],
    currentProject: null,
    loading: false,
    error: null,
    setProjects: (projects) => set({ projects }),
    setCurrentProject: (project) => set({ currentProject: project }),
    addProject: (project) => set((state) => ({ 
      projects: [project, ...state.projects] 
    })),
    updateProject: (id, updates) => set((state) => ({
      projects: state.projects.map((p) => 
        p.id === id ? { ...p, ...updates } : p
      ),
      currentProject: state.currentProject?.id === id 
        ? { ...state.currentProject, ...updates }
        : state.currentProject
    })),
    removeProject: (id) => set((state) => ({
      projects: state.projects.filter((p) => p.id !== id),
      currentProject: state.currentProject?.id === id ? null : state.currentProject
    })),
    setLoading: (loading) => set({ loading }),
    setError: (error) => set({ error }),
  }))
)

// Articles State Store
interface ArticlesState {
  articles: Article[]
  currentArticle: Article | null
  loading: boolean
  error: string | null
  filters: {
    status?: string
    pillar?: string
    projectId?: string
  }
  setArticles: (articles: Article[]) => void
  setCurrentArticle: (article: Article | null) => void
  addArticle: (article: Article) => void
  updateArticle: (id: string, updates: Partial<Article>) => void
  removeArticle: (id: string) => void
  setLoading: (loading: boolean) => void
  setError: (error: string | null) => void
  setFilters: (filters: Partial<ArticlesState['filters']>) => void
  clearFilters: () => void
}

export const useArticlesStore = create<ArticlesState>()(
  devtools((set, get) => ({
    articles: [],
    currentArticle: null,
    loading: false,
    error: null,
    filters: {},
    setArticles: (articles) => set({ articles }),
    setCurrentArticle: (article) => set({ currentArticle: article }),
    addArticle: (article) => set((state) => ({ 
      articles: [article, ...state.articles] 
    })),
    updateArticle: (id, updates) => set((state) => ({
      articles: state.articles.map((a) => 
        a.id === id ? { ...a, ...updates } : a
      ),
      currentArticle: state.currentArticle?.id === id 
        ? { ...state.currentArticle, ...updates }
        : state.currentArticle
    })),
    removeArticle: (id) => set((state) => ({
      articles: state.articles.filter((a) => a.id !== id),
      currentArticle: state.currentArticle?.id === id ? null : state.currentArticle
    })),
    setLoading: (loading) => set({ loading }),
    setError: (error) => set({ error }),
    setFilters: (filters) => set((state) => ({ 
      filters: { ...state.filters, ...filters } 
    })),
    clearFilters: () => set({ filters: {} }),
  }))
)

// AI Jobs State Store
interface AIJobsState {
  jobs: AIJob[]
  loading: boolean
  error: string | null
  setJobs: (jobs: AIJob[]) => void
  addJob: (job: AIJob) => void
  updateJob: (id: string, updates: Partial<AIJob>) => void
  removeJob: (id: string) => void
  setLoading: (loading: boolean) => void
  setError: (error: string | null) => void
}

export const useAIJobsStore = create<AIJobsState>()(
  devtools((set, get) => ({
    jobs: [],
    loading: false,
    error: null,
    setJobs: (jobs) => set({ jobs }),
    addJob: (job) => set((state) => ({ 
      jobs: [job, ...state.jobs] 
    })),
    updateJob: (id, updates) => set((state) => ({
      jobs: state.jobs.map((j) => 
        j.id === id ? { ...j, ...updates } : j
      )
    })),
    removeJob: (id) => set((state) => ({
      jobs: state.jobs.filter((j) => j.id !== id)
    })),
    setLoading: (loading) => set({ loading }),
    setError: (error) => set({ error }),
  }))
)

// Notifications State Store
interface Notification {
  id: string
  type: 'success' | 'error' | 'warning' | 'info'
  title: string
  message?: string
  duration?: number
}

interface NotificationsState {
  notifications: Notification[]
  addNotification: (notification: Omit<Notification, 'id'>) => void
  removeNotification: (id: string) => void
  clearNotifications: () => void
}

export const useNotificationsStore = create<NotificationsState>()(
  devtools((set, get) => ({
    notifications: [],
    addNotification: (notification) => {
      const id = Math.random().toString(36).substr(2, 9)
      const newNotification = { ...notification, id }
      
      set((state) => ({
        notifications: [...state.notifications, newNotification]
      }))

      // Auto-remove after duration (default 5 seconds)
      const duration = notification.duration ?? 5000
      if (duration > 0) {
        setTimeout(() => {
          get().removeNotification(id)
        }, duration)
      }
    },
    removeNotification: (id) => set((state) => ({
      notifications: state.notifications.filter((n) => n.id !== id)
    })),
    clearNotifications: () => set({ notifications: [] }),
  }))
)

// App State Store (for global app state)
interface AppState {
  initialized: boolean
  online: boolean
  setInitialized: (initialized: boolean) => void
  setOnline: (online: boolean) => void
}

export const useAppStore = create<AppState>()(
  devtools((set) => ({
    initialized: false,
    online: true,
    setInitialized: (initialized) => set({ initialized }),
    setOnline: (online) => set({ online }),
  }))
)
