"""
Database Models
Defines SQLAlchemy models for document metadata
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Column, Integer, String, DateTime, Text, Enum
import enum

db = SQLAlchemy()


class DocumentStatus(enum.Enum):
    """Document processing status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Document(db.Model):
    """
    Document model - stores metadata about uploaded documents
    
    The actual file is stored in filesystem, and vectors in FAISS.
    This model only stores metadata for tracking and retrieval.
    """
    __tablename__ = 'documents'
    
    # Primary Key
    id = Column(String(36), primary_key=True)  # UUID
    
    # File Information
    filename = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)
    file_size = Column(Integer, nullable=False)  # in bytes
    file_type = Column(String(10), nullable=False)  # pdf, png, jpg, jpeg
    
    # Processing Information
    status = Column(Enum(DocumentStatus), default=DocumentStatus.PENDING, nullable=False)
    chunks_count = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    
    # Vector Storage Information
    vector_index_path = Column(String(512), nullable=True)  # Path to FAISS index
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    processed_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Document {self.filename} ({self.status.value})>'
    
    def to_dict(self):
        """Convert model to dictionary for API responses"""
        return {
            'document_id': self.id,
            'filename': self.filename,
            'file_size': self.file_size,
            'file_type': self.file_type,
            'status': self.status.value,
            'chunks_count': self.chunks_count,
            'error_message': self.error_message,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'processed_at': self.processed_at.isoformat() if self.processed_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class DocumentChunk(db.Model):
    """
    Document Chunk model - stores metadata about text chunks
    
    The actual embeddings are stored in FAISS.
    This model stores chunk text and metadata for source attribution.
    """
    __tablename__ = 'document_chunks'
    
    # Primary Key
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Foreign Key
    document_id = Column(String(36), db.ForeignKey('documents.id'), nullable=False)
    
    # Chunk Information
    chunk_index = Column(Integer, nullable=False)  # Order in document
    chunk_text = Column(Text, nullable=False)
    chunk_size = Column(Integer, nullable=False)  # Number of tokens
    
    # Page Information (for PDFs)
    page_number = Column(Integer, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationship
    document = db.relationship('Document', backref=db.backref('chunks', lazy='dynamic'))
    
    def __repr__(self):
        return f'<DocumentChunk {self.document_id}:{self.chunk_index}>'
    
    def to_dict(self):
        """Convert model to dictionary for API responses"""
        return {
            'chunk_id': self.id,
            'document_id': self.document_id,
            'chunk_index': self.chunk_index,
            'chunk_text': self.chunk_text[:200] + '...' if len(self.chunk_text) > 200 else self.chunk_text,
            'chunk_size': self.chunk_size,
            'page_number': self.page_number,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
