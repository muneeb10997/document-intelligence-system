"""
API Schemas
Request and response validation schemas using Marshmallow
"""
from marshmallow import Schema, fields, validate, ValidationError


class DocumentUploadResponseSchema(Schema):
    """Response schema for document upload"""
    document_id = fields.Str(required=True)
    filename = fields.Str(required=True)
    status = fields.Str(required=True)
    chunks_count = fields.Int(required=True)
    word_count = fields.Int(required=True)
    page_count = fields.Int(required=True)


class DocumentResponseSchema(Schema):
    """Response schema for document details"""
    document_id = fields.Str(required=True)
    filename = fields.Str(required=True)
    file_size = fields.Int(required=True)
    file_type = fields.Str(required=True)
    status = fields.Str(required=True)
    chunks_count = fields.Int(required=True)
    error_message = fields.Str(allow_none=True)
    created_at = fields.Str(required=True)
    processed_at = fields.Str(allow_none=True)
    updated_at = fields.Str(required=True)


class DocumentListResponseSchema(Schema):
    """Response schema for document list"""
    documents = fields.List(fields.Nested(DocumentResponseSchema), required=True)
    total = fields.Int(required=True)
    page = fields.Int(required=True)
    per_page = fields.Int(required=True)
    pages = fields.Int(required=True)


class QuestionRequestSchema(Schema):
    """Request schema for asking questions"""
    question = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=500),
        error_messages={
            'required': 'Question is required',
            'validator_failed': 'Question must be between 3 and 500 characters'
        }
    )
    top_k = fields.Int(
        missing=5,
        validate=validate.Range(min=1, max=10),
        error_messages={
            'validator_failed': 'top_k must be between 1 and 10'
        }
    )


class SourceSchema(Schema):
    """Schema for answer sources"""
    chunk_id = fields.Int(required=True)
    text = fields.Str(required=True)
    relevance_score = fields.Float(required=True)
    page_number = fields.Int(allow_none=True)


class AnswerResponseSchema(Schema):
    """Response schema for question answers"""
    question = fields.Str(required=True)
    answer = fields.Str(required=True)
    sources = fields.List(fields.Nested(SourceSchema), required=True)
    confidence = fields.Float(required=True)
    model = fields.Str(required=True)
    document_id = fields.Str(required=True)
    document_filename = fields.Str(required=True)


class ErrorResponseSchema(Schema):
    """Response schema for errors"""
    error = fields.Str(required=True)
    message = fields.Str(required=True)
    status_code = fields.Int(required=True)


class SuccessResponseSchema(Schema):
    """Generic success response"""
    message = fields.Str(required=True)
    status = fields.Str(required=True)
