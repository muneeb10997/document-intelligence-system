"""
API Package
REST API endpoints and schemas (Function-based)
"""
from .routes import api_bp
from .schemas import (
    DocumentUploadResponseSchema,
    DocumentResponseSchema,
    QuestionRequestSchema,
    AnswerResponseSchema
)

__all__ = [
    'api_bp',
    'DocumentUploadResponseSchema',
    'DocumentResponseSchema',
    'QuestionRequestSchema',
    'AnswerResponseSchema'
]
