# Frontend Architecture Plan - GEO-Engine

## Technology Stack
- **Framework**: Next.js 14+ with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS + shadcn/ui
- **State Management**: Zustand + TanStack Query
- **Authentication**: Supabase Auth
- **Forms**: React Hook Form + Zod
- **Rich Text**: Tiptap Editor
- **Tables**: TanStack Table

## Project Structure

```
frontend/
├── src/
│   ├── app/                          # App Router
│   │   ├── globals.css
│   │   ├── layout.tsx               # Root layout with providers
│   │   ├── page.tsx                 # Landing/redirect page
│   │   ├── (auth)/                  # Auth route group
│   │   │   ├── layout.tsx           # Auth layout
│   │   │   ├── login/
│   │   │   │   └── page.tsx
│   │   │   └── signup/
│   │   │       └── page.tsx
│   │   ├── dashboard/               # Projects dashboard
│   │   │   ├── page.tsx
│   │   │   └── loading.tsx
│   │   ├── projects/
│   │   │   └── [id]/                # Project workspace
│   │   │       ├── page.tsx
│   │   │       ├── loading.tsx
│   │   │       └── components/
│   │   └── articles/
│   │       └── [id]/                # Article editor
│   │           ├── page.tsx
│   │           ├── loading.tsx
│   │           └── components/
│   ├── components/
│   │   ├── ui/                      # shadcn/ui components
│   │   │   ├── button.tsx
│   │   │   ├── card.tsx
│   │   │   ├── table.tsx
│   │   │   ├── dialog.tsx
│   │   │   ├── form.tsx
│   │   │   ├── input.tsx
│   │   │   ├── select.tsx
│   │   │   ├── progress.tsx
│   │   │   ├── badge.tsx
│   │   │   └── toast.tsx
│   │   ├── layout/
│   │   │   ├── header.tsx
│   │   │   ├── sidebar.tsx
│   │   │   └── breadcrumb.tsx
│   │   ├── auth/
│   │   │   ├── login-form.tsx
│   │   │   ├── signup-form.tsx
│   │   │   └── auth-guard.tsx
│   │   ├── dashboard/
│   │   │   ├── project-card.tsx
│   │   │   ├── project-grid.tsx
│   │   │   ├── create-project-dialog.tsx
│   │   │   └── empty-state.tsx
│   │   ├── workspace/
│   │   │   ├── project-summary.tsx
│   │   │   ├── content-matrix.tsx
│   │   │   ├── article-row.tsx
│   │   │   ├── filters-toolbar.tsx
│   │   │   ├── bulk-actions.tsx
│   │   │   └── status-badge.tsx
│   │   ├── editor/
│   │   │   ├── article-editor.tsx
│   │   │   ├── control-panel.tsx
│   │   │   ├── revision-panel.tsx
│   │   │   ├── tiptap-editor.tsx
│   │   │   └── editor-toolbar.tsx
│   │   └── common/
│   │       ├── loading-spinner.tsx
│   │       ├── error-boundary.tsx
│   │       └── confirmation-dialog.tsx
│   ├── lib/
│   │   ├── supabase/
│   │   │   ├── client.ts            # Supabase client
│   │   │   ├── auth.ts              # Auth helpers
│   │   │   └── types.ts             # Database types
│   │   ├── api/
│   │   │   ├── client.ts            # API client setup
│   │   │   ├── projects.ts          # Project API calls
│   │   │   ├── articles.ts          # Article API calls
│   │   │   └── types.ts             # API response types
│   │   ├── store/
│   │   │   ├── auth-store.ts        # Auth state
│   │   │   ├── project-store.ts     # Current project state
│   │   │   └── ui-store.ts          # UI state (modals, etc.)
│   │   ├── hooks/
│   │   │   ├── use-auth.ts
│   │   │   ├── use-projects.ts
│   │   │   ├── use-articles.ts
│   │   │   └── use-debounce.ts
│   │   ├── utils/
│   │   │   ├── cn.ts                # Class name utility
│   │   │   ├── format.ts            # Date/text formatting
│   │   │   └── validation.ts        # Zod schemas
│   │   └── constants/
│   │       ├── routes.ts
│   │       ├── status.ts
│   │       └── config.ts
│   └── types/
│       ├── project.ts
│       ├── article.ts
│       └── user.ts
```

## Key Components Design

### 1. Dashboard Components

#### ProjectCard Component
```typescript
interface ProjectCardProps {
  project: Project;
  onEdit?: (project: Project) => void;
  onDelete?: (projectId: string) => void;
}
```
- Displays project name, progress bar, stats
- Click to navigate to workspace
- Hover actions for edit/delete

#### CreateProjectDialog Component
```typescript
interface CreateProjectDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSuccess: (project: Project) => void;
}
```
- Form with project name and content pillars
- Validation with Zod
- Optimistic updates

### 2. Workspace Components

#### ContentMatrix Component
```typescript
interface ContentMatrixProps {
  projectId: string;
  articles: Article[];
  onStatusChange: (articleId: string, status: ArticleStatus) => void;
  onBulkAction: (action: BulkAction, articleIds: string[]) => void;
}
```
- TanStack Table implementation
- Column sorting, filtering
- Row selection for bulk actions
- Real-time status updates

#### FiltersToolbar Component
```typescript
interface FiltersToolbarProps {
  onStatusFilter: (status: ArticleStatus | null) => void;
  onPillarFilter: (pillar: string | null) => void;
  onSearch: (query: string) => void;
  selectedCount: number;
  onBulkGenerate: () => void;
  onBulkExport: () => void;
}
```

### 3. Editor Components

#### ArticleEditor Component
```typescript
interface ArticleEditorProps {
  articleId: string;
  initialContent: string;
  onSave: (content: string) => void;
  onStatusChange: (status: ArticleStatus) => void;
}
```
- Two-column layout
- Tiptap rich text editor
- Auto-save functionality
- Collaborative editing ready

#### ControlPanel Component
```typescript
interface ControlPanelProps {
  article: Article;
  onApprove: () => void;
  onReject: () => void;
  onRequestRevision: (feedback: string) => void;
}
```
- Status display
- Primary actions (approve/reject)
- AI revision request form

## State Management Strategy

### Zustand Stores

#### Auth Store
```typescript
interface AuthState {
  user: User | null;
  session: Session | null;
  loading: boolean;
  signIn: (email: string, password: string) => Promise<void>;
  signOut: () => Promise<void>;
  initialize: () => Promise<void>;
}
```

#### Project Store
```typescript
interface ProjectState {
  currentProject: Project | null;
  articles: Article[];
  filters: FilterState;
  selectedArticles: string[];
  setCurrentProject: (project: Project) => void;
  updateArticle: (articleId: string, updates: Partial<Article>) => void;
  setFilters: (filters: Partial<FilterState>) => void;
  toggleArticleSelection: (articleId: string) => void;
}
```

### TanStack Query Integration
- Cache project and article data
- Optimistic updates for status changes
- Background refetching
- Error handling and retry logic

## Routing & Navigation

### Protected Routes
- All routes except auth require authentication
- Redirect to login if not authenticated
- Breadcrumb navigation for deep links

### Route Structure
```
/ → redirect to /dashboard or /login
/login → Login page
/signup → Signup page
/dashboard → Projects overview
/projects/[id] → Project workspace
/articles/[id] → Article editor
```

## Performance Optimizations

### Code Splitting
- Route-based splitting with Next.js
- Component lazy loading for heavy components
- Dynamic imports for editor features

### Data Loading
- Server components for initial data
- Streaming for large datasets
- Pagination for article lists

### Caching Strategy
- TanStack Query for client-side caching
- Next.js caching for static content
- Optimistic updates for better UX

## Error Handling

### Error Boundaries
- Page-level error boundaries
- Component-level error boundaries
- Fallback UI components

### API Error Handling
- Centralized error handling in API client
- Toast notifications for user feedback
- Retry mechanisms for transient errors

## Accessibility

### WCAG Compliance
- Semantic HTML structure
- Keyboard navigation support
- Screen reader compatibility
- Color contrast compliance

### Focus Management
- Modal focus trapping
- Logical tab order
- Focus indicators

This architecture provides a solid foundation for the GEO-Engine frontend, emphasizing maintainability, performance, and user experience.
