export const config = {
  supabase: {
    url: process.env.NEXT_PUBLIC_SUPABASE_URL!,
    anonKey: process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!,
  },
  api: {
    baseUrl: process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000',
    version: 'v1',
  },
  app: {
    name: 'GEO-Engine',
    version: '1.0.0',
    description: 'AI-Assisted Content Strategy & Generation Platform',
  },
  features: {
    enableRealtime: true,
    enableAnalytics: process.env.NODE_ENV === 'production',
    enableDevtools: process.env.NODE_ENV === 'development',
  },
  limits: {
    maxProjectsPerUser: 10,
    maxArticlesPerProject: 1000,
    maxContentPillars: 10,
  },
} as const

// Validate required environment variables
if (!config.supabase.url) {
  throw new Error('Missing NEXT_PUBLIC_SUPABASE_URL environment variable')
}

if (!config.supabase.anonKey) {
  throw new Error('Missing NEXT_PUBLIC_SUPABASE_ANON_KEY environment variable')
}
