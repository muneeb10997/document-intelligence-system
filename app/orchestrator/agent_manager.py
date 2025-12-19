"""
Agent Manager (Orchestrator)
Coordinates the workflow between multiple agents
"""
from typing import Dict, Any, List
import logging
from datetime import datetime

from app.agents import IngestionAgent, IndexingAgent, QAAgent
from app.services import FileService, OCRService, VectorService
from app.utils import TextProcessor, AgentError, DocumentNotFoundError
from app.models import db, Document, DocumentChunk, DocumentStatus
import os

logger = logging.getLogger(__name__)


class AgentManager:
    """
    Orchestrator for multi-agent document intelligence system
    
    Responsibilities:
    1. Coordinate agent workflow
    2. Manage data flow between agents
    3. Handle database operations
    4. Provide error handling and recovery
    5. Log workflow progress
    
    Design Pattern: Facade Pattern
    - Provides simple interface to complex subsystem
    - Hides complexity of agent coordination
    """
    
    def __init__(
        self,
        file_service: FileService,
        ocr_service: OCRService,
        vector_service: VectorService,
        text_processor: TextProcessor,
        gemini_api_key: str,
        embedding_model: str = "models/text-embedding-004",
        chat_model: str = "gemini-2.5-flash"
    ):
        """
        Initialize Agent Manager with all required services
        
        Args:
            file_service: File handling service
            ocr_service: OCR service for text extraction
            vector_service: Vector storage service
            text_processor: Text processing utilities
            gemini_api_key: Google Gemini API key
            embedding_model: Model for embeddings
            chat_model: Model for chat completion
        """
        self.file_service = file_service
        self.ocr_service = ocr_service
        self.vector_service = vector_service
        self.text_processor = text_processor
        
        # Initialize agents with Gemini
        self.ingestion_agent = IngestionAgent(ocr_service)
        self.indexing_agent = IndexingAgent(
            vector_service,
            text_processor,
            gemini_api_key,
            embedding_model
        )
        self.qa_agent = QAAgent(gemini_api_key, chat_model)
        
        logger.info("Agent Manager initialized with Google Gemini agents")
    
    def process_document(self, file, filename: str) -> Dict[str, Any]:
        """
        Complete document processing pipeline
        
        Workflow:
        1. Save file to storage
        2. Create document record in database
        3. Extract text (Ingestion Agent)
        4. Chunk text and save to database
        5. Generate embeddings and index (Indexing Agent)
        6. Update document status
        
        Args:
            file: Uploaded file object
            filename: Original filename
            
        Returns:
            Dictionary with processing results
            
        Raises:
            AgentError: If any step fails
        """
        document_id = None
        
        try:
            logger.info(f"Starting document processing for: {filename}")
            
            # Step 1: Save file
            document_id, file_path, file_size, file_type = self.file_service.save_file(file)
            logger.info(f"File saved: {document_id}")
            
            # Step 2: Create document record
            document = self._create_document_record(
                document_id, filename, file_path, file_size, file_type
            )
            
            # Step 3: Extract text using Ingestion Agent
            logger.info(f"Extracting text from document {document_id}")
            document.status = DocumentStatus.PROCESSING
            db.session.commit()
            
            ingest_result = self.ingestion_agent.process({
                'file_path': file_path,
                'file_type': file_type,
                'document_id': document_id
            })
            
            # Step 4: Chunk text and save to database
            logger.info(f"Chunking and saving text for document {document_id}")
            chunks = self._chunk_and_save_text(
                document_id,
                ingest_result['text'],
                ingest_result['pages']
            )
            
            # Step 5: Generate embeddings and index using Indexing Agent
            logger.info(f"Indexing document {document_id}")
            chunk_ids = [chunk.id for chunk in chunks]
            
            index_result = self.indexing_agent.process({
                'document_id': document_id,
                'text': ingest_result['text'],
                'chunk_ids': chunk_ids
            })
            
            # Step 6: Update document status
            document.status = DocumentStatus.COMPLETED
            document.chunks_count = len(chunks)
            document.vector_index_path = index_result['index_path']
            document.processed_at = datetime.utcnow()
            db.session.commit()
            
            logger.info(f"Document {document_id} processed successfully")
            
            return {
                'document_id': document_id,
                'filename': filename,
                'status': 'COMPLETED',
                'chunks_count': len(chunks),
                'word_count': ingest_result['word_count'],
                'page_count': ingest_result['page_count']
            }
            
        except Exception as e:
            logger.error(f"Document processing failed: {e}", exc_info=True)
            
            # Update document status to failed
            if document_id:
                try:
                    document = Document.query.get(document_id)
                    if document:
                        document.status = DocumentStatus.FAILED
                        document.error_message = str(e)
                        db.session.commit()
                except Exception as db_error:
                    logger.error(f"Failed to update document status: {db_error}")
            
            raise AgentError("AgentManager", f"Document processing failed: {str(e)}")
    
    def answer_question(self, document_id: str, question: str, top_k: int = 5) -> Dict[str, Any]:
        """
        Answer question based on document content
        
        Workflow:
        1. Validate document exists
        2. Search for relevant chunks (Indexing Agent)
        3. Fetch chunk texts from database
        4. Generate answer (QA Agent)
        
        Args:
            document_id: Document identifier
            question: User's question
            top_k: Number of relevant chunks to retrieve
            
        Returns:
            Dictionary with answer and metadata
            
        Raises:
            DocumentNotFoundError: If document doesn't exist
            AgentError: If answer generation fails
        """
        try:
            logger.info(f"Answering question for document {document_id}")
            
            # Step 1: Validate document
            document = self._get_document(document_id)
            
            if document.status != DocumentStatus.COMPLETED:
                raise AgentError(
                    "AgentManager",
                    f"Document is not ready. Status: {document.status.value}"
                )
            
            # Step 2: Search for relevant chunks using Indexing Agent
            logger.info(f"Searching for relevant chunks")
            search_result = self.indexing_agent.search({
                'document_id': document_id,
                'query': question,
                'top_k': top_k
            })
            
            # Step 3: Fetch chunk texts from database
            context_chunks = self._fetch_chunk_texts(search_result['results'])
            
            if not context_chunks:
                return {
                    'question': question,
                    'answer': "I couldn't find relevant information in the document to answer this question.",
                    'sources': [],
                    'confidence': 0.0,
                    'document_id': document_id
                }
            
            # Step 4: Generate answer using QA Agent
            logger.info(f"Generating answer")
            answer_result = self.qa_agent.process({
                'question': question,
                'context_chunks': context_chunks,
                'document_id': document_id
            })
            
            # Add document info to result
            answer_result['document_id'] = document_id
            answer_result['document_filename'] = document.filename
            
            logger.info(f"Question answered successfully")
            return answer_result
            
        except DocumentNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Question answering failed: {e}", exc_info=True)
            raise AgentError("AgentManager", f"Failed to answer question: {str(e)}")
    
    def get_document(self, document_id: str) -> Dict[str, Any]:
        """
        Get document information
        
        Args:
            document_id: Document identifier
            
        Returns:
            Dictionary with document metadata
            
        Raises:
            DocumentNotFoundError: If document doesn't exist
        """
        document = self._get_document(document_id)
        return document.to_dict()
    
    def list_documents(self, page: int = 1, per_page: int = 10) -> Dict[str, Any]:
        """
        List all documents with pagination
        
        Args:
            page: Page number (1-indexed)
            per_page: Items per page
            
        Returns:
            Dictionary with documents and pagination info
        """
        pagination = Document.query.order_by(
            Document.created_at.desc()
        ).paginate(page=page, per_page=per_page, error_out=False)
        
        return {
            'documents': [doc.to_dict() for doc in pagination.items],
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }
    
    def delete_document(self, document_id: str) -> bool:
        """
        Delete document and all associated data
        
        Args:
            document_id: Document identifier
            
        Returns:
            True if deleted successfully
            
        Raises:
            DocumentNotFoundError: If document doesn't exist
        """
        try:
            document = self._get_document(document_id)
            
            # Delete file
            self.file_service.delete_file(document.file_path)
            
            # Delete vector index
            self.vector_service.delete_index(document_id)
            
            # Delete chunks
            DocumentChunk.query.filter_by(document_id=document_id).delete()
            
            # Delete document
            db.session.delete(document)
            db.session.commit()
            
            logger.info(f"Document {document_id} deleted successfully")
            return True
            
        except Exception as e:
            logger.error(f"Document deletion failed: {e}", exc_info=True)
            db.session.rollback()
            raise AgentError("AgentManager", f"Failed to delete document: {str(e)}")
    
    # Private helper methods
    
    def _create_document_record(
        self,
        document_id: str,
        filename: str,
        file_path: str,
        file_size: int,
        file_type: str
    ) -> Document:
        """Create document record in database"""
        document = Document(
            id=document_id,
            filename=filename,
            file_path=file_path,
            file_size=file_size,
            file_type=file_type,
            status=DocumentStatus.PENDING
        )
        db.session.add(document)
        db.session.commit()
        return document
    
    def _chunk_and_save_text(
        self,
        document_id: str,
        text: str,
        pages: List[Dict[str, Any]]
    ) -> List[DocumentChunk]:
        """Chunk text and save to database"""
        # Chunk text
        chunks_with_tokens = self.text_processor.chunk_by_sentences(text)
        
        # Create page number mapping (for attribution)
        page_mapping = self._create_page_mapping(text, pages)
        
        # Save chunks to database
        chunks = []
        for idx, (chunk_text, token_count) in enumerate(chunks_with_tokens):
            # Determine page number for this chunk
            page_number = self._find_page_for_chunk(chunk_text, page_mapping)
            
            chunk = DocumentChunk(
                document_id=document_id,
                chunk_index=idx,
                chunk_text=chunk_text,
                chunk_size=token_count,
                page_number=page_number
            )
            db.session.add(chunk)
            chunks.append(chunk)
        
        db.session.commit()
        return chunks
    
    def _create_page_mapping(
        self,
        full_text: str,
        pages: List[Dict[str, Any]]
    ) -> List[tuple]:
        """Create mapping of text positions to page numbers"""
        mapping = []
        position = 0
        
        for page in pages:
            page_text = page['text']
            page_number = page['page_number']
            
            # Find this page's text in full text
            start = full_text.find(page_text, position)
            if start != -1:
                end = start + len(page_text)
                mapping.append((start, end, page_number))
                position = end
        
        return mapping
    
    def _find_page_for_chunk(
        self,
        chunk_text: str,
        page_mapping: List[tuple]
    ) -> int:
        """Find which page a chunk belongs to"""
        # Simple heuristic: find first page that contains chunk start
        for start, end, page_number in page_mapping:
            if chunk_text[:50] in chunk_text:  # Check first 50 chars
                return page_number
        
        return 1  # Default to page 1 if not found
    
    def _fetch_chunk_texts(
        self,
        search_results: List[tuple]
    ) -> List[Dict[str, Any]]:
        """Fetch chunk texts from database"""
        context_chunks = []
        
        for chunk_id, similarity_score in search_results:
            chunk = DocumentChunk.query.get(chunk_id)
            if chunk:
                context_chunks.append({
                    'chunk_id': chunk_id,
                    'text': chunk.chunk_text,
                    'score': similarity_score,
                    'page_number': chunk.page_number
                })
        
        return context_chunks
    
    def _get_document(self, document_id: str) -> Document:
        """Get document or raise error if not found"""
        document = Document.query.get(document_id)
        if not document:
            raise DocumentNotFoundError(document_id)
        return document
    
    def get_agent_status(self) -> Dict[str, Any]:
        """
        Get status of all agents
        
        Returns:
            Dictionary with agent information
        """
        return {
            'ingestion_agent': self.ingestion_agent.get_agent_info(),
            'indexing_agent': self.indexing_agent.get_agent_info(),
            'qa_agent': self.qa_agent.get_agent_info(),
            'status': 'active'
        }
