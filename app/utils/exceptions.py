"""
Custom Exceptions
Defines application-specific exceptions for better error handling
"""


class DocumentIntelligenceException(Exception):
    """Base exception for all application errors"""
    def __init__(self, message, status_code=500):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class FileValidationError(DocumentIntelligenceException):
    """Raised when file validation fails"""
    def __init__(self, message):
        super().__init__(message, status_code=400)


class FileProcessingError(DocumentIntelligenceException):
    """Raised when file processing fails"""
    def __init__(self, message):
        super().__init__(message, status_code=500)


class OCRError(DocumentIntelligenceException):
    """Raised when OCR processing fails"""
    def __init__(self, message):
        super().__init__(message, status_code=500)


class EmbeddingError(DocumentIntelligenceException):
    """Raised when embedding generation fails"""
    def __init__(self, message):
        super().__init__(message, status_code=500)


class VectorStorageError(DocumentIntelligenceException):
    """Raised when vector storage operations fail"""
    def __init__(self, message):
        super().__init__(message, status_code=500)


class DocumentNotFoundError(DocumentIntelligenceException):
    """Raised when document is not found"""
    def __init__(self, document_id):
        message = f"Document with ID '{document_id}' not found"
        super().__init__(message, status_code=404)


class AgentError(DocumentIntelligenceException):
    """Raised when agent processing fails"""
    def __init__(self, agent_name, message):
        full_message = f"{agent_name} error: {message}"
        super().__init__(full_message, status_code=500)
