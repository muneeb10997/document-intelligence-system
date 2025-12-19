"""
Flask Application Factory
Creates and configures the Flask application
"""
from flask import Flask
from flask_migrate import Migrate
import logging
from pathlib import Path

from app.config import config
from app.models import db
from app.services import FileService, OCRService, VectorService
from app.utils import TextProcessor
from app.orchestrator import AgentManager
from app.api.routes import api_bp


def create_app(config_name='development'):
    """
    Application factory pattern
    
    Creates and configures Flask application with all dependencies
    
    Args:
        config_name: Configuration name (development, production, testing)
        
    Returns:
        Configured Flask application
    """
    # Create Flask app
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)
    
    # Setup logging
    setup_logging(app)
    
    # Initialize extensions
    db.init_app(app)
    migrate = Migrate(app, db)
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    # Initialize services
    file_service = FileService(
        upload_folder=app.config['UPLOAD_FOLDER'],
        allowed_extensions=app.config['ALLOWED_EXTENSIONS'],
        max_file_size=app.config['MAX_FILE_SIZE']
    )
    
    ocr_service = OCRService(
        tesseract_path=app.config['TESSERACT_PATH']
    )
    
    vector_service = VectorService(
        vector_folder=app.config['VECTOR_FOLDER'],
        embedding_dimension=768  # Gemini embedding-001 dimension
    )
    
    text_processor = TextProcessor(
        chunk_size=app.config['CHUNK_SIZE'],
        chunk_overlap=app.config['CHUNK_OVERLAP']
    )
    
    # Initialize Agent Manager (Orchestrator)
    agent_manager = AgentManager(
        file_service=file_service,
        ocr_service=ocr_service,
        vector_service=vector_service,
        text_processor=text_processor,
        gemini_api_key=app.config['GEMINI_API_KEY'],
        embedding_model=app.config['EMBEDDING_MODEL'],
        chat_model=app.config['CHAT_MODEL']
    )
    
    # Store agent_manager in app context for access in routes
    app.agent_manager = agent_manager
    
    # Register API Blueprint
    app.register_blueprint(api_bp, url_prefix=app.config['API_PREFIX'])
    
    # Register error handlers
    register_error_handlers(app)
    
    # Log startup
    print(f"\n✓ Document Intelligence System started")
    print(f"✓ Mode: {config_name}")
    print(f"✓ API: {app.config['API_PREFIX']}")
    print(f"✓ Ready to accept requests\n")
    
    return app


def setup_logging(app):
    """
    Configure application logging
    
    Args:
        app: Flask application
    """
    # Only show WARNING and above for most loggers
    logging.basicConfig(
        level=logging.WARNING,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Set Flask logger to INFO to see HTTP requests
    app.logger.setLevel(logging.INFO)
    logging.getLogger('werkzeug').setLevel(logging.INFO)
    
    # Silence noisy libraries
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('sqlalchemy.engine').setLevel(logging.WARNING)
    logging.getLogger('sqlalchemy.pool').setLevel(logging.WARNING)
    logging.getLogger('sqlalchemy.dialects').setLevel(logging.WARNING)
    
    # Silence application service logs unless they're errors
    logging.getLogger('app.services').setLevel(logging.WARNING)
    logging.getLogger('app.agents').setLevel(logging.WARNING)
    logging.getLogger('app.orchestrator').setLevel(logging.WARNING)


def register_error_handlers(app):
    """
    Register global error handlers
    
    Args:
        app: Flask application
    """
    
    @app.errorhandler(404)
    def not_found(error):
        return {
            'error': 'Not Found',
            'message': 'The requested resource was not found'
        }, 404
    
    @app.errorhandler(405)
    def method_not_allowed(error):
        return {
            'error': 'Method Not Allowed',
            'message': 'The method is not allowed for the requested URL'
        }, 405
    
    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f"Internal server error: {error}", exc_info=True)
        return {
            'error': 'Internal Server Error',
            'message': 'An unexpected error occurred'
        }, 500
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        app.logger.error(f"Unhandled exception: {error}", exc_info=True)
        return {
            'error': 'Internal Server Error',
            'message': 'An unexpected error occurred'
        }, 500
