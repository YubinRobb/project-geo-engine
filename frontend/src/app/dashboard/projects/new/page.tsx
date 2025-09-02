/**
 * Create New Project page
 */

'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { Badge } from '@/components/ui/badge'
import { useCreateProject } from '@/lib/queries'
// import { ArrowLeft, Plus, X } from 'lucide-react'
import Link from 'next/link'

export default function NewProjectPage() {
  const router = useRouter()
  const createProject = useCreateProject()
  
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    content_pillars: [] as string[],
    target_audience: '',
    brand_voice: '',
    total_articles_goal: 10
  })
  
  const [newPillar, setNewPillar] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  const handleInputChange = (field: string, value: string | number) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }))
  }

  const addContentPillar = () => {
    if (newPillar.trim() && !formData.content_pillars.includes(newPillar.trim())) {
      setFormData(prev => ({
        ...prev,
        content_pillars: [...prev.content_pillars, newPillar.trim()]
      }))
      setNewPillar('')
    }
  }

  const removeContentPillar = (pillar: string) => {
    setFormData(prev => ({
      ...prev,
      content_pillars: prev.content_pillars.filter(p => p !== pillar)
    }))
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!formData.name.trim() || !formData.description.trim() || formData.content_pillars.length === 0) {
      alert('Please fill in all required fields')
      return
    }

    setIsSubmitting(true)
    
    try {
      const result = await createProject.mutateAsync(formData)
      router.push(`/dashboard/projects/${result.id}`)
    } catch (error) {
      console.error('Failed to create project:', error)
      alert('Failed to create project. Please try again.')
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center space-x-4">
        <Link href="/dashboard/projects">
          <Button variant="ghost" size="sm">
            ← Back to Projects
          </Button>
        </Link>
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Create New Project</h1>
          <p className="text-gray-600">Set up your content strategy project</p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Main Form */}
          <div className="lg:col-span-2 space-y-6">
            {/* Basic Information */}
            <Card>
              <CardHeader>
                <CardTitle>Basic Information</CardTitle>
                <CardDescription>
                  Provide the fundamental details about your project
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div>
                  <Label htmlFor="name">Project Name *</Label>
                  <Input
                    id="name"
                    value={formData.name}
                    onChange={(e) => handleInputChange('name', e.target.value)}
                    placeholder="e.g., Tech Blog Content Strategy"
                    required
                  />
                </div>
                
                <div>
                  <Label htmlFor="description">Description *</Label>
                  <Textarea
                    id="description"
                    value={formData.description}
                    onChange={(e) => handleInputChange('description', e.target.value)}
                    placeholder="Describe your project goals and objectives..."
                    rows={3}
                    required
                  />
                </div>
                
                <div>
                  <Label htmlFor="total_articles_goal">Target Number of Articles</Label>
                  <Input
                    id="total_articles_goal"
                    type="number"
                    min="1"
                    max="1000"
                    value={formData.total_articles_goal}
                    onChange={(e) => handleInputChange('total_articles_goal', parseInt(e.target.value) || 10)}
                  />
                </div>
              </CardContent>
            </Card>

            {/* Content Strategy */}
            <Card>
              <CardHeader>
                <CardTitle>Content Strategy</CardTitle>
                <CardDescription>
                  Define your content pillars and target audience
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div>
                  <Label htmlFor="content_pillars">Content Pillars *</Label>
                  <div className="flex space-x-2 mb-2">
                    <Input
                      value={newPillar}
                      onChange={(e) => setNewPillar(e.target.value)}
                      placeholder="e.g., AI Technology, Content Marketing"
                      onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addContentPillar())}
                    />
                    <Button type="button" onClick={addContentPillar} size="sm">
                      +
                    </Button>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    {formData.content_pillars.map((pillar) => (
                      <Badge key={pillar} variant="secondary" className="flex items-center space-x-1">
                        <span>{pillar}</span>
                        <button
                          type="button"
                          onClick={() => removeContentPillar(pillar)}
                          className="ml-1 hover:text-red-500"
                        >
                          <X className="w-3 h-3" />
                        </button>
                      </Badge>
                    ))}
                  </div>
                  {formData.content_pillars.length === 0 && (
                    <p className="text-sm text-gray-500 mt-1">
                      Add at least one content pillar to organize your content strategy
                    </p>
                  )}
                </div>
                
                <div>
                  <Label htmlFor="target_audience">Target Audience</Label>
                  <Input
                    id="target_audience"
                    value={formData.target_audience}
                    onChange={(e) => handleInputChange('target_audience', e.target.value)}
                    placeholder="e.g., Software developers, Marketing professionals"
                  />
                </div>
                
                <div>
                  <Label htmlFor="brand_voice">Brand Voice</Label>
                  <Input
                    id="brand_voice"
                    value={formData.brand_voice}
                    onChange={(e) => handleInputChange('brand_voice', e.target.value)}
                    placeholder="e.g., Professional and informative, Casual and friendly"
                  />
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Project Preview */}
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Project Preview</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div>
                  <p className="text-sm font-medium text-gray-700">Name</p>
                  <p className="text-sm text-gray-600">{formData.name || 'Untitled Project'}</p>
                </div>
                
                <div>
                  <p className="text-sm font-medium text-gray-700">Content Pillars</p>
                  <div className="flex flex-wrap gap-1 mt-1">
                    {formData.content_pillars.length > 0 ? (
                      formData.content_pillars.map((pillar) => (
                        <Badge key={pillar} variant="outline" className="text-xs">
                          {pillar}
                        </Badge>
                      ))
                    ) : (
                      <p className="text-xs text-gray-500">No pillars added</p>
                    )}
                  </div>
                </div>
                
                <div>
                  <p className="text-sm font-medium text-gray-700">Target Articles</p>
                  <p className="text-sm text-gray-600">{formData.total_articles_goal}</p>
                </div>
              </CardContent>
            </Card>

            {/* Tips */}
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">💡 Tips</CardTitle>
              </CardHeader>
              <CardContent className="space-y-2 text-sm text-gray-600">
                <p>• Choose 3-5 content pillars for best results</p>
                <p>• Be specific about your target audience</p>
                <p>• Define a clear brand voice for consistency</p>
                <p>• Start with 10-20 articles for your first project</p>
              </CardContent>
            </Card>
          </div>
        </div>

        {/* Submit Button */}
        <div className="flex justify-end space-x-4 pt-6 border-t">
          <Link href="/dashboard/projects">
            <Button variant="outline" type="button">
              Cancel
            </Button>
          </Link>
          <Button 
            type="submit" 
            disabled={isSubmitting || !formData.name.trim() || formData.content_pillars.length === 0}
            className="bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700"
          >
            {isSubmitting ? 'Creating...' : 'Create Project'}
          </Button>
        </div>
      </form>
    </div>
  )
}
