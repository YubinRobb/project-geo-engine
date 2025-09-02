# Backend API Architecture Plan - GEO-Engine

## Technology Stack
- **Framework**: FastAPI
- **Language**: Python 3.11+
- **Database**: Supabase (PostgreSQL)
- **Authentication**: Supabase Auth + JWT
- **Queue**: AWS SQS
- **Deployment**: Vercel Serverless Functions
- **ORM**: SQLAlchemy + Supabase Python Client

## Project Structure

```
backend/
├── src/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── dependencies.py          # Auth & DB dependencies
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── projects.py          # Project endpoints
│   │       ├── articles.py          # Article endpoints
│   │       └── auth.py              # Auth endpoints
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py                # Settings & environment
│   │   ├── security.py              # JWT & auth utilities
│   │   └── exceptions.py            # Custom exceptions
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py                  # Base model classes
│   │   ├── project.py               # Project models
│   │   ├── article.py               # Article models
│   │   └── user.py                  # User models
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── project.py               # Project Pydantic schemas
│   │   ├── article.py               # Article Pydantic schemas
│   │   └── user.py                  # User Pydantic schemas
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth.py                  # Authentication service
│   │   ├── database.py              # Database service
│   │   ├── queue.py                 # SQS queue service
│   │   ├── project.py               # Project business logic
│   │   └── article.py               # Article business logic
│   └── utils/
│       ├── __init__.py
│       ├── logging.py               # Logging configuration
│       └── validators.py            # Custom validators
├── tests/
│   ├── __init__.py
│   ├── conftest.py                  # Test configuration
│   ├── test_projects.py
│   ├── test_articles.py
│   └── test_auth.py
├── requirements.txt
├── main.py                          # FastAPI app entry point
└── vercel.json                      # Vercel deployment config
```

## API Endpoints Design

### Authentication Endpoints
```
POST /api/v1/auth/login
POST /api/v1/auth/signup
POST /api/v1/auth/refresh
POST /api/v1/auth/logout
GET  /api/v1/auth/me
```

### Project Endpoints
```
GET    /api/v1/projects              # List user's projects
POST   /api/v1/projects              # Create new project
GET    /api/v1/projects/{id}         # Get project details
PUT    /api/v1/projects/{id}         # Update project
DELETE /api/v1/projects/{id}         # Delete project
POST   /api/v1/projects/{id}/generate-matrix  # Generate article matrix
```

### Article Endpoints
```
GET    /api/v1/projects/{project_id}/articles     # List project articles
GET    /api/v1/articles/{id}                      # Get article details
PUT    /api/v1/articles/{id}                      # Update article content
PUT    /api/v1/articles/{id}/status               # Update article status
POST   /api/v1/articles/generate-drafts           # Batch generate drafts
POST   /api/v1/articles/{id}/request-revision     # Request AI revision
POST   /api/v1/articles/export                    # Export approved articles
```

## Core Models

### Project Model
```python
class Project(BaseModel):
    id: UUID
    user_id: UUID
    name: str
    content_pillars: List[str]
    total_articles_goal: int
    created_at: datetime
    updated_at: datetime
    
    # Computed properties
    @property
    def articles_count(self) -> int
    @property
    def approved_count(self) -> int
    @property
    def progress_percentage(self) -> float
```

### Article Model
```python
class Article(BaseModel):
    id: UUID
    project_id: UUID
    user_id: UUID
    title: str
    pillar: str
    status: ArticleStatus
    draft_content: Optional[str]
    created_at: datetime
    updated_at: datetime
    
class ArticleStatus(str, Enum):
    NOT_STARTED = "NOT_STARTED"
    GENERATING = "GENERATING"
    PENDING_REVIEW = "PENDING_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
```

## Pydantic Schemas

### Request Schemas
```python
class ProjectCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    content_pillars: List[str] = Field(..., min_items=1, max_items=10)
    total_articles_goal: int = Field(..., ge=1, le=1000)

class ArticleUpdateRequest(BaseModel):
    title: Optional[str] = None
    draft_content: Optional[str] = None

class ArticleStatusUpdateRequest(BaseModel):
    status: ArticleStatus

class GenerateDraftsRequest(BaseModel):
    article_ids: List[UUID] = Field(..., min_items=1, max_items=50)

class RevisionRequest(BaseModel):
    feedback: str = Field(..., min_length=10, max_length=1000)
```

### Response Schemas
```python
class ProjectResponse(BaseModel):
    id: UUID
    name: str
    content_pillars: List[str]
    total_articles_goal: int
    articles_count: int
    approved_count: int
    progress_percentage: float
    created_at: datetime
    updated_at: datetime

class ArticleResponse(BaseModel):
    id: UUID
    project_id: UUID
    title: str
    pillar: str
    status: ArticleStatus
    draft_content: Optional[str]
    created_at: datetime
    updated_at: datetime

class ArticleListResponse(BaseModel):
    articles: List[ArticleResponse]
    total: int
    page: int
    per_page: int
```

## Service Layer Architecture

### Database Service
```python
class DatabaseService:
    def __init__(self, supabase_client):
        self.client = supabase_client
    
    async def get_user_projects(self, user_id: UUID) -> List[Project]
    async def create_project(self, user_id: UUID, data: ProjectCreateRequest) -> Project
    async def get_project_articles(self, project_id: UUID, user_id: UUID) -> List[Article]
    async def update_article_status(self, article_id: UUID, status: ArticleStatus) -> Article
    async def bulk_update_articles(self, article_ids: List[UUID], updates: dict) -> List[Article]
```

### Queue Service
```python
class QueueService:
    def __init__(self, sqs_client, queue_url: str):
        self.sqs = sqs_client
        self.queue_url = queue_url
    
    async def send_generation_job(self, article_id: UUID, job_type: str) -> str
    async def send_revision_job(self, article_id: UUID, feedback: str) -> str
    async def get_job_status(self, job_id: str) -> JobStatus
```

### Project Service
```python
class ProjectService:
    def __init__(self, db_service: DatabaseService):
        self.db = db_service
    
    async def create_project(self, user_id: UUID, data: ProjectCreateRequest) -> ProjectResponse
    async def generate_article_matrix(self, project_id: UUID, user_id: UUID) -> List[ArticleResponse]
    async def get_project_summary(self, project_id: UUID, user_id: UUID) -> ProjectResponse
```

### Article Service
```python
class ArticleService:
    def __init__(self, db_service: DatabaseService, queue_service: QueueService):
        self.db = db_service
        self.queue = queue_service
    
    async def generate_drafts(self, article_ids: List[UUID], user_id: UUID) -> dict
    async def update_article_status(self, article_id: UUID, status: ArticleStatus, user_id: UUID) -> ArticleResponse
    async def request_revision(self, article_id: UUID, feedback: str, user_id: UUID) -> dict
    async def export_approved_articles(self, project_id: UUID, user_id: UUID) -> bytes
```

## Authentication & Security

### JWT Token Validation
```python
async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    try:
        # Validate JWT token with Supabase
        user = supabase.auth.get_user(token)
        return User.from_supabase_user(user)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid authentication")
```

### Authorization Middleware
```python
async def verify_project_access(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: DatabaseService = Depends(get_database_service)
) -> Project:
    project = await db.get_project(project_id)
    if not project or project.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Project not found")
    return project
```

## Error Handling

### Custom Exceptions
```python
class GeoEngineException(Exception):
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code

class ProjectNotFoundError(GeoEngineException):
    def __init__(self):
        super().__init__("Project not found", 404)

class ArticleGenerationError(GeoEngineException):
    def __init__(self, message: str):
        super().__init__(f"Article generation failed: {message}", 500)
```

### Global Exception Handler
```python
@app.exception_handler(GeoEngineException)
async def geo_engine_exception_handler(request: Request, exc: GeoEngineException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message, "type": exc.__class__.__name__}
    )
```

## Configuration Management

### Settings
```python
class Settings(BaseSettings):
    # Database
    supabase_url: str
    supabase_anon_key: str
    supabase_service_key: str
    
    # AWS
    aws_access_key_id: str
    aws_secret_access_key: str
    aws_region: str = "us-east-1"
    sqs_queue_url: str
    
    # Security
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 30
    
    # API
    api_v1_prefix: str = "/api/v1"
    cors_origins: List[str] = ["http://localhost:3000"]
    
    class Config:
        env_file = ".env"
```

## Deployment Configuration

### Vercel Configuration
```json
{
  "functions": {
    "main.py": {
      "runtime": "python3.9"
    }
  },
  "routes": [
    {
      "src": "/api/(.*)",
      "dest": "/main.py"
    }
  ]
}
```

This backend architecture provides a robust, scalable foundation for the GEO-Engine API with clear separation of concerns, comprehensive error handling, and security best practices.
