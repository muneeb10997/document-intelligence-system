"""
Utilities Package
"""
from .exceptions import (
    DocumentIntelligenceException,
    FileValidationError,
    FileProcessingError,
    OCRError,
    EmbeddingError,
    VectorStorageError,
    DocumentNotFoundError,
    AgentError
)
from .text_processor import TextProcessor, create_text_processor

__all__ = [
    'DocumentIntelligenceException',
    'FileValidationError',
    'FileProcessingError',
    'OCRError',
    'EmbeddingError',
    'VectorStorageError',
    'DocumentNotFoundError',
    'AgentError',
    'TextProcessor',
    'create_text_processor'
]
