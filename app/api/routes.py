"""
API Routes
REST API endpoints for document intelligence system (Function-based)
"""
from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
import logging

from app.api.schemas import (
    DocumentUploadResponseSchema,
    DocumentResponseSchema,
    DocumentListResponseSchema,
    QuestionRequestSchema,
    AnswerResponseSchema
)
from app.utils.exceptions import (
    DocumentIntelligenceException,
    FileValidationError,
    DocumentNotFoundError
)

logger = logging.getLogger(__name__)

# Create Blueprint
api_bp = Blueprint('api', __name__)


@api_bp.route('/documents/upload', methods=['POST'])
def upload_document():
    """
    Upload and process a document
    
    POST /api/documents/upload
    
    Request:
        - Content-Type: multipart/form-data
        - Body: file (PDF/Image)
    
    Response:
        - 201: Document uploaded successfully
        - 400: Invalid file or request
        - 500: Processing error
    """
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({
                'error': 'Bad Request',
                'message': 'No file provided'
            }), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({
                'error': 'Bad Request',
                'message': 'No file selected'
            }), 400
        
        # Get agent manager from app context
        from flask import current_app
        agent_manager = current_app.agent_manager
        
        # Process document
        result = agent_manager.process_document(file, file.filename)
        
        # Validate and return response
        schema = DocumentUploadResponseSchema()
        return jsonify(schema.dump(result)), 201
        
    except FileValidationError as e:
        logger.warning(f"File validation failed: {e.message}")
        return jsonify({
            'error': 'Validation Error',
            'message': e.message
        }), 400
        
    except DocumentIntelligenceException as e:
        logger.error(f"Document processing failed: {e.message}")
        return jsonify({
            'error': 'Processing Error',
            'message': e.message
        }), e.status_code
        
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'An unexpected error occurred'
        }), 500


@api_bp.route('/documents/<string:document_id>', methods=['GET'])
def get_document(document_id):
    """
    Get document details
    
    GET /api/documents/{document_id}
    
    Response:
        - 200: Document found
        - 404: Document not found
        - 500: Server error
    """
    try:
        from flask import current_app
        agent_manager = current_app.agent_manager
        
        document = agent_manager.get_document(document_id)
        
        schema = DocumentResponseSchema()
        return jsonify(schema.dump(document)), 200
        
    except DocumentNotFoundError as e:
        return jsonify({
            'error': 'Not Found',
            'message': e.message
        }), 404
        
    except Exception as e:
        logger.error(f"Error fetching document: {e}", exc_info=True)
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to fetch document'
        }), 500


@api_bp.route('/documents/<string:document_id>', methods=['DELETE'])
def delete_document(document_id):
    """
    Delete a document
    
    DELETE /api/documents/{document_id}
    
    Response:
        - 200: Document deleted
        - 404: Document not found
        - 500: Server error
    """
    try:
        from flask import current_app
        agent_manager = current_app.agent_manager
        
        agent_manager.delete_document(document_id)
        
        return jsonify({
            'message': f'Document {document_id} deleted successfully',
            'status': 'success'
        }), 200
        
    except DocumentNotFoundError as e:
        return jsonify({
            'error': 'Not Found',
            'message': e.message
        }), 404
        
    except Exception as e:
        logger.error(f"Error deleting document: {e}", exc_info=True)
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to delete document'
        }), 500


@api_bp.route('/documents', methods=['GET'])
def list_documents():
    """
    List all documents with pagination
    
    GET /api/documents?page=1&per_page=10
    
    Query Parameters:
        - page: Page number (default: 1)
        - per_page: Items per page (default: 10, max: 100)
    
    Response:
        - 200: Documents list
        - 400: Invalid parameters
        - 500: Server error
    """
    try:
        from flask import current_app
        agent_manager = current_app.agent_manager
        
        # Get pagination parameters
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        # Validate parameters
        if page < 1:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Page must be >= 1'
            }), 400
        
        if per_page < 1 or per_page > 100:
            return jsonify({
                'error': 'Bad Request',
                'message': 'per_page must be between 1 and 100'
            }), 400
        
        # Get documents
        result = agent_manager.list_documents(page, per_page)
        
        schema = DocumentListResponseSchema()
        return jsonify(schema.dump(result)), 200
        
    except Exception as e:
        logger.error(f"Error listing documents: {e}", exc_info=True)
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to list documents'
        }), 500


@api_bp.route('/documents/<string:document_id>/ask', methods=['POST'])
def ask_question(document_id):
    """
    Ask a question about a document
    
    POST /api/documents/{document_id}/ask
    
    Request Body:
        {
            "question": "What is the main topic?",
            "top_k": 5  (optional)
        }
    
    Response:
        - 200: Answer generated
        - 400: Invalid request
        - 404: Document not found
        - 500: Server error
    """
    try:
        from flask import current_app
        agent_manager = current_app.agent_manager
        
        # Parse and validate request
        try:
            schema = QuestionRequestSchema()
            data = schema.load(request.get_json())
        except ValidationError as e:
            return jsonify({
                'error': 'Validation Error',
                'message': str(e.messages)
            }), 400
        
        # Answer question
        result = agent_manager.answer_question(
            document_id,
            data['question'],
            data.get('top_k', 5)
        )
        
        answer_schema = AnswerResponseSchema()
        return jsonify(answer_schema.dump(result)), 200
        
    except DocumentNotFoundError as e:
        return jsonify({
            'error': 'Not Found',
            'message': e.message
        }), 404
        
    except DocumentIntelligenceException as e:
        logger.error(f"Question answering failed: {e.message}")
        return jsonify({
            'error': 'Processing Error',
            'message': e.message
        }), e.status_code
        
    except Exception as e:
        logger.error(f"Error answering question: {e}", exc_info=True)
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to answer question'
        }), 500


@api_bp.route('/health', methods=['GET'])
def health_check():
    """
    Check system health
    
    GET /api/health
    
    Response:
        - 200: System healthy
        - 500: System unhealthy
    """
    try:
        from flask import current_app
        agent_manager = current_app.agent_manager
        
        agent_status = agent_manager.get_agent_status()
        
        return jsonify({
            'status': 'healthy',
            'agents': agent_status,
            'message': 'System is operational'
        }), 200
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({
            'status': 'unhealthy',
            'message': str(e)
        }), 500
