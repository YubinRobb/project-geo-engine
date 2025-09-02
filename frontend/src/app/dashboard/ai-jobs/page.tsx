/**
 * AI Jobs page
 */

'use client'

import { useState } from 'react'
import { useAIJobs } from '@/lib/queries'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { getStatusColor, getStatusLabel, formatDateTime } from '@/lib/utils'

export default function AIJobsPage() {
  const [filters, setFilters] = useState({
    status: '',
    job_type: '',
  })
  
  const { data: jobs, isLoading, error } = useAIJobs(1, 20, filters)

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">AI Jobs</h1>
          <p className="text-gray-600">Monitor AI content generation tasks</p>
        </div>
        
        <div className="grid grid-cols-1 gap-4">
          {[...Array(5)].map((_, i) => (
            <Card key={i} className="animate-pulse">
              <CardHeader>
                <div className="h-4 bg-gray-200 rounded w-3/4"></div>
                <div className="h-3 bg-gray-200 rounded w-1/2"></div>
              </CardHeader>
            </Card>
          ))}
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">AI Jobs</h1>
          <p className="text-gray-600">Monitor AI content generation tasks</p>
        </div>
        
        <Card>
          <CardContent className="pt-6">
            <div className="text-center">
              <p className="text-red-600 mb-4">Failed to load AI jobs</p>
              <p className="text-sm text-gray-500 mb-4">
                Make sure the backend API is running on http://localhost:8000
              </p>
              <Button onClick={() => window.location.reload()}>
                Try Again
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  const getJobTypeIcon = (jobType: string) => {
    switch (jobType) {
      case 'GENERATE_DRAFT': return '✍️'
      case 'REVISE_ARTICLE': return '✏️'
      case 'GENERATE_MATRIX': return '📊'
      default: return '🤖'
    }
  }

  const getJobTypeLabel = (jobType: string) => {
    switch (jobType) {
      case 'GENERATE_DRAFT': return 'Generate Draft'
      case 'REVISE_ARTICLE': return 'Revise Article'
      case 'GENERATE_MATRIX': return 'Generate Matrix'
      default: return jobType
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">AI Jobs</h1>
        <p className="text-gray-600">Monitor AI content generation tasks</p>
      </div>

      {/* Filters */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Filters</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex space-x-4">
            <select
              value={filters.status}
              onChange={(e) => setFilters({ ...filters, status: e.target.value })}
              className="px-3 py-2 border border-gray-300 rounded-md"
            >
              <option value="">All Statuses</option>
              <option value="QUEUED">Queued</option>
              <option value="PROCESSING">Processing</option>
              <option value="COMPLETED">Completed</option>
              <option value="FAILED">Failed</option>
              <option value="CANCELLED">Cancelled</option>
            </select>
            
            <select
              value={filters.job_type}
              onChange={(e) => setFilters({ ...filters, job_type: e.target.value })}
              className="px-3 py-2 border border-gray-300 rounded-md"
            >
              <option value="">All Types</option>
              <option value="GENERATE_DRAFT">Generate Draft</option>
              <option value="REVISE_ARTICLE">Revise Article</option>
              <option value="GENERATE_MATRIX">Generate Matrix</option>
            </select>
          </div>
        </CardContent>
      </Card>

      {jobs?.items.length ? (
        <div className="space-y-4">
          {jobs.items.map((job) => (
            <Card key={job.id} className="hover:shadow-lg transition-shadow">
              <CardHeader>
                <div className="flex justify-between items-start">
                  <div className="flex items-center space-x-3">
                    <span className="text-2xl">{getJobTypeIcon(job.job_type)}</span>
                    <div>
                      <CardTitle className="text-lg">{getJobTypeLabel(job.job_type)}</CardTitle>
                      <CardDescription>
                        Created {formatDateTime(job.created_at)}
                      </CardDescription>
                    </div>
                  </div>
                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(job.status)}`}>
                    {getStatusLabel(job.status)}
                  </span>
                </div>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm mb-4">
                  <div>
                    <p className="text-gray-500">Attempts</p>
                    <p className="font-medium">{job.attempts}/{job.max_attempts}</p>
                  </div>
                  <div>
                    <p className="text-gray-500">Started</p>
                    <p className="font-medium">
                      {job.started_at ? formatDateTime(job.started_at) : 'Not started'}
                    </p>
                  </div>
                  <div>
                    <p className="text-gray-500">Completed</p>
                    <p className="font-medium">
                      {job.completed_at ? formatDateTime(job.completed_at) : 'Not completed'}
                    </p>
                  </div>
                  <div>
                    <p className="text-gray-500">Duration</p>
                    <p className="font-medium">
                      {job.started_at && job.completed_at 
                        ? `${Math.round((new Date(job.completed_at).getTime() - new Date(job.started_at).getTime()) / 1000)}s`
                        : 'N/A'
                      }
                    </p>
                  </div>
                </div>

                {job.error_message && (
                  <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded">
                    <p className="text-sm text-red-800 font-medium">Error:</p>
                    <p className="text-sm text-red-700">{job.error_message}</p>
                  </div>
                )}

                <div className="flex space-x-2">
                  <Button variant="outline" size="sm">
                    View Details
                  </Button>
                  {job.status === 'FAILED' && job.attempts < job.max_attempts && (
                    <Button size="sm">
                      Retry
                    </Button>
                  )}
                  {(job.status === 'QUEUED' || job.status === 'PROCESSING') && (
                    <Button variant="destructive" size="sm">
                      Cancel
                    </Button>
                  )}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      ) : (
        <Card>
          <CardContent className="pt-6">
            <div className="text-center">
              <div className="text-6xl mb-4">🤖</div>
              <h3 className="text-lg font-medium text-gray-900 mb-2">No AI jobs yet</h3>
              <p className="text-gray-500 mb-6">
                AI jobs will appear here when you generate content or request revisions
              </p>
              <div className="space-x-4">
                <Button>
                  Generate Content
                </Button>
                <Button variant="outline">
                  View Articles
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
