/**
 * Settings page
 */

'use client'

import { useState } from 'react'
import { useAuth } from '@/lib/auth'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

export default function SettingsPage() {
  const { user } = useAuth()
  const [preferences, setPreferences] = useState({
    defaultTargetAudience: '',
    defaultIndustry: '',
    defaultBrandVoice: '',
    aiModelPreference: 'deepseek',
    contentLengthPreference: 'medium',
    emailNotifications: true,
    browserNotifications: false,
  })

  const handleSave = () => {
    // TODO: Implement save functionality
    console.log('Saving preferences:', preferences)
  }

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Settings</h1>
        <p className="text-gray-600">Manage your account and preferences</p>
      </div>

      {/* Account Information */}
      <Card>
        <CardHeader>
          <CardTitle>Account Information</CardTitle>
          <CardDescription>Your account details and authentication</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Email Address
            </label>
            <Input
              type="email"
              value={user?.email || ''}
              disabled
              className="bg-gray-50"
            />
            <p className="text-xs text-gray-500 mt-1">
              Email address cannot be changed. Contact support if needed.
            </p>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              User ID
            </label>
            <Input
              value={user?.id || ''}
              disabled
              className="bg-gray-50 font-mono text-xs"
            />
          </div>
        </CardContent>
      </Card>

      {/* Content Preferences */}
      <Card>
        <CardHeader>
          <CardTitle>Content Preferences</CardTitle>
          <CardDescription>Default settings for content generation</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Default Target Audience
            </label>
            <Input
              value={preferences.defaultTargetAudience}
              onChange={(e) => setPreferences({ ...preferences, defaultTargetAudience: e.target.value })}
              placeholder="e.g., Marketing professionals, Small business owners"
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Default Industry
            </label>
            <Input
              value={preferences.defaultIndustry}
              onChange={(e) => setPreferences({ ...preferences, defaultIndustry: e.target.value })}
              placeholder="e.g., Technology, Healthcare, Finance"
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Default Brand Voice
            </label>
            <select
              value={preferences.defaultBrandVoice}
              onChange={(e) => setPreferences({ ...preferences, defaultBrandVoice: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md"
            >
              <option value="">Select brand voice</option>
              <option value="professional">Professional</option>
              <option value="friendly">Friendly</option>
              <option value="authoritative">Authoritative</option>
              <option value="conversational">Conversational</option>
              <option value="technical">Technical</option>
            </select>
          </div>
        </CardContent>
      </Card>

      {/* AI Preferences */}
      <Card>
        <CardHeader>
          <CardTitle>AI Preferences</CardTitle>
          <CardDescription>Configure AI content generation settings</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              AI Model Preference
            </label>
            <select
              value={preferences.aiModelPreference}
              onChange={(e) => setPreferences({ ...preferences, aiModelPreference: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md"
            >
              <option value="deepseek">DeepSeek (Recommended)</option>
              <option value="gpt-4">GPT-4 (Coming Soon)</option>
              <option value="claude">Claude (Coming Soon)</option>
            </select>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Default Content Length
            </label>
            <select
              value={preferences.contentLengthPreference}
              onChange={(e) => setPreferences({ ...preferences, contentLengthPreference: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md"
            >
              <option value="short">Short (500-800 words)</option>
              <option value="medium">Medium (800-1500 words)</option>
              <option value="long">Long (1500+ words)</option>
            </select>
          </div>
        </CardContent>
      </Card>

      {/* Notification Preferences */}
      <Card>
        <CardHeader>
          <CardTitle>Notification Preferences</CardTitle>
          <CardDescription>Choose how you want to be notified</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium">Email Notifications</p>
              <p className="text-sm text-gray-500">Receive updates via email</p>
            </div>
            <input
              type="checkbox"
              checked={preferences.emailNotifications}
              onChange={(e) => setPreferences({ ...preferences, emailNotifications: e.target.checked })}
              className="h-4 w-4 text-blue-600"
            />
          </div>
          
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium">Browser Notifications</p>
              <p className="text-sm text-gray-500">Receive push notifications in browser</p>
            </div>
            <input
              type="checkbox"
              checked={preferences.browserNotifications}
              onChange={(e) => setPreferences({ ...preferences, browserNotifications: e.target.checked })}
              className="h-4 w-4 text-blue-600"
            />
          </div>
        </CardContent>
      </Card>

      {/* API Configuration */}
      <Card>
        <CardHeader>
          <CardTitle>API Configuration</CardTitle>
          <CardDescription>Backend API connection settings</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Backend API URL
            </label>
            <Input
              value={process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000'}
              disabled
              className="bg-gray-50"
            />
            <p className="text-xs text-gray-500 mt-1">
              Configured via environment variables
            </p>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Supabase URL
            </label>
            <Input
              value={process.env.NEXT_PUBLIC_SUPABASE_URL || ''}
              disabled
              className="bg-gray-50"
            />
          </div>
        </CardContent>
      </Card>

      {/* Save Button */}
      <div className="flex justify-end">
        <Button onClick={handleSave} className="px-8">
          Save Settings
        </Button>
      </div>
    </div>
  )
}
