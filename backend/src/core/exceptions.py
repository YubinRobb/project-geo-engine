"""
Custom exceptions for the Imprintly backend
"""

class ImprintlyException(Exception):
    """Base exception for Imprintly application"""

    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

# Authentication Exceptions
class AuthenticationError(ImprintlyException):
    """Raised when authentication fails"""

    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, 401)

class AuthorizationError(ImprintlyException):
    """Raised when user is not authorized to perform action"""

    def __init__(self, message: str = "Not authorized to perform this action"):
        super().__init__(message, 403)

class InvalidTokenError(ImprintlyException):
    """Raised when JWT token is invalid"""

    def __init__(self, message: str = "Invalid or expired token"):
        super().__init__(message, 401)

# Resource Exceptions
class ResourceNotFoundError(ImprintlyException):
    """Raised when a requested resource is not found"""

    def __init__(self, resource_type: str, resource_id: str = None):
        message = f"{resource_type} not found"
        if resource_id:
            message += f" with ID: {resource_id}"
        super().__init__(message, 404)

class ProjectNotFoundError(ResourceNotFoundError):
    """Raised when a project is not found"""

    def __init__(self, project_id: str = None):
        super().__init__("Project", project_id)

class ArticleNotFoundError(ResourceNotFoundError):
    """Raised when an article is not found"""

    def __init__(self, article_id: str = None):
        super().__init__("Article", article_id)

# Validation Exceptions
class ValidationError(ImprintlyException):
    """Raised when input validation fails"""

    def __init__(self, message: str):
        super().__init__(message, 400)

class DuplicateResourceError(ImprintlyException):
    """Raised when trying to create a resource that already exists"""

    def __init__(self, resource_type: str, field: str = None):
        message = f"{resource_type} already exists"
        if field:
            message += f" with this {field}"
        super().__init__(message, 409)

# Business Logic Exceptions
class ArticleGenerationError(ImprintlyException):
    """Raised when article generation fails"""

    def __init__(self, message: str = "Article generation failed"):
        super().__init__(f"Article generation failed: {message}", 500)

class QueueServiceError(ImprintlyException):
    """Raised when queue service operations fail"""

    def __init__(self, message: str = "Queue service error"):
        super().__init__(f"Queue service error: {message}", 500)

class DatabaseError(ImprintlyException):
    """Raised when database operations fail"""

    def __init__(self, message: str = "Database operation failed"):
        super().__init__(f"Database error: {message}", 500)

class ExternalServiceError(ImprintlyException):
    """Raised when external service calls fail"""

    def __init__(self, service_name: str, message: str = "Service unavailable"):
        super().__init__(f"{service_name} error: {message}", 503)

# Rate Limiting Exceptions
class RateLimitExceededError(ImprintlyException):
    """Raised when rate limit is exceeded"""

    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(message, 429)

# File/Export Exceptions
class ExportError(ImprintlyException):
    """Raised when content export fails"""

    def __init__(self, message: str = "Content export failed"):
        super().__init__(f"Export error: {message}", 500)

class FileProcessingError(ImprintlyException):
    """Raised when file processing fails"""

    def __init__(self, message: str = "File processing failed"):
        super().__init__(f"File processing error: {message}", 500)
