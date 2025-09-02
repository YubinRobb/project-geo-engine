/**
 * Articles page
 */

'use client'

import { useState } from 'react'
import { useArticles } from '@/lib/queries'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { getStatusColor, getStatusLabel, formatDate } from '@/lib/utils'
import Link from 'next/link'

export default function ArticlesPage() {
  const [filters, setFilters] = useState({
    status: '',
    pillar: '',
  })
  
  const { data: articles, isLoading, error } = useArticles(1, 20, filters)

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Articles</h1>
          <p className="text-gray-600">Manage your content articles</p>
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
          <h1 className="text-3xl font-bold text-gray-900">Articles</h1>
          <p className="text-gray-600">Manage your content articles</p>
        </div>
        
        <Card>
          <CardContent className="pt-6">
            <div className="text-center">
              <p className="text-red-600 mb-4">Failed to load articles</p>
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

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Articles</h1>
          <p className="text-gray-600">Manage your content articles</p>
        </div>
        <Link href="/dashboard/articles/new">
          <Button>Create Article</Button>
        </Link>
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
              <option value="NOT_STARTED">Not Started</option>
              <option value="GENERATING">Generating</option>
              <option value="PENDING_REVIEW">Pending Review</option>
              <option value="APPROVED">Approved</option>
              <option value="REJECTED">Rejected</option>
            </select>
            
            <select
              value={filters.pillar}
              onChange={(e) => setFilters({ ...filters, pillar: e.target.value })}
              className="px-3 py-2 border border-gray-300 rounded-md"
            >
              <option value="">All Pillars</option>
              <option value="SEO">SEO</option>
              <option value="Content Marketing">Content Marketing</option>
              <option value="Social Media">Social Media</option>
            </select>
          </div>
        </CardContent>
      </Card>

      {articles?.items.length ? (
        <div className="space-y-4">
          {articles.items.map((article) => (
            <Card key={article.id} className="hover:shadow-lg transition-shadow">
              <CardHeader>
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <CardTitle className="text-lg">{article.title}</CardTitle>
                    <CardDescription>
                      {article.pillar} • {formatDate(article.created_at)}
                    </CardDescription>
                  </div>
                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(article.status)}`}>
                    {getStatusLabel(article.status)}
                  </span>
                </div>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                  <div>
                    <p className="text-gray-500">Word Count</p>
                    <p className="font-medium">{article.word_count || 0}</p>
                  </div>
                  <div>
                    <p className="text-gray-500">Priority</p>
                    <p className="font-medium">{article.priority_score || 'N/A'}</p>
                  </div>
                  <div>
                    <p className="text-gray-500">Difficulty</p>
                    <p className="font-medium capitalize">{article.difficulty_level || 'N/A'}</p>
                  </div>
                  <div>
                    <p className="text-gray-500">Keywords</p>
                    <p className="font-medium">{article.target_keywords?.length || 0}</p>
                  </div>
                </div>
                
                <div className="flex space-x-2 mt-4">
                  <Link href={`/dashboard/articles/${article.id}`}>
                    <Button variant="outline" size="sm">
                      View
                    </Button>
                  </Link>
                  <Link href={`/dashboard/articles/${article.id}/edit`}>
                    <Button variant="outline" size="sm">
                      Edit
                    </Button>
                  </Link>
                  {article.status === 'NOT_STARTED' && (
                    <Button size="sm">
                      Generate Draft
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
              <div className="text-6xl mb-4">📄</div>
              <h3 className="text-lg font-medium text-gray-900 mb-2">No articles yet</h3>
              <p className="text-gray-500 mb-6">
                Create your first article or generate them from a project
              </p>
              <div className="space-x-4">
                <Link href="/dashboard/articles/new">
                  <Button>Create Article</Button>
                </Link>
                <Link href="/dashboard/projects">
                  <Button variant="outline">View Projects</Button>
                </Link>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
