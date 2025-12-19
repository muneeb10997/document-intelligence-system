"""
Indexing Agent
Responsible for generating embeddings and managing vector storage
"""
from typing import Dict, Any, List, Tuple
import google.genai as genai
from google.genai import types
import time

from app.agents.base_agent import BaseAgent
from app.services import VectorService
from app.utils import TextProcessor, AgentError, EmbeddingError, VectorStorageError


class IndexingAgent(BaseAgent):
    """
    Indexing Agent - Second agent in the pipeline
    
    Responsibilities:
    1. Chunk text into manageable pieces
    2. Generate embeddings for each chunk using OpenAI
    3. Store embeddings in FAISS vector database
    4. Manage vector index lifecycle
    
    Input:
        - document_id: Document identifier
        - text: Full document text
        - chunk_ids: List of chunk IDs from database
    
    Output:
        - document_id: Document identifier
        - chunks_indexed: Number of chunks indexed
        - index_path: Path to saved FAISS index
        - status: Processing status
    """
    
    def __init__(
        self,
        vector_service: VectorService,
        text_processor: TextProcessor,
        gemini_api_key: str,
        embedding_model: str = "models/text-embedding-004"
    ):
        """
        Initialize Indexing Agent
        
        Args:
            vector_service: Vector service for FAISS operations
            text_processor: Text processor for chunking
            gemini_api_key: Google Gemini API key
            embedding_model: Gemini embedding model name
        """
        super().__init__("IndexingAgent")
        self.vector_service = vector_service
        self.text_processor = text_processor
        self.embedding_model = embedding_model
        
        # Initialize Gemini with new SDK
        self.client = genai.Client(api_key=gemini_api_key)
        
        self.logger.info(f"Using embedding model: {embedding_model}")
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process text and create vector index
        
        Args:
            input_data: Dictionary with:
                - document_id: Document identifier
                - text: Full document text
                - chunk_ids: List of chunk IDs from database
        
        Returns:
            Dictionary with indexing results
            
        Raises:
            AgentError: If processing fails
        """
        try:
            # Validate input
            self.validate_input(input_data, ['document_id', 'text', 'chunk_ids'])
            
            document_id = input_data['document_id']
            text = input_data['text']
            chunk_ids = input_data['chunk_ids']
            
            self.log_start(f"indexing for document {document_id}")
            
            # Step 1: Chunk text
            chunks = self._chunk_text(text)
            
            # Validate chunk count matches database
            if len(chunks) != len(chunk_ids):
                raise ValueError(
                    f"Chunk count mismatch: {len(chunks)} chunks vs {len(chunk_ids)} IDs"
                )
            
            # Step 2: Generate embeddings
            embeddings = self._generate_embeddings(chunks)
            
            # Step 3: Create and populate FAISS index
            index = self.vector_service.create_index(document_id)
            index, id_mapping = self.vector_service.add_embeddings(
                index, embeddings, chunk_ids
            )
            
            # Step 4: Save index to disk
            index_path = self.vector_service.save_index(document_id, index, id_mapping)
            
            result = {
                'document_id': document_id,
                'chunks_indexed': len(chunks),
                'index_path': index_path,
                'embedding_model': self.embedding_model,
                'status': 'success'
            }
            
            self.log_success(
                "indexing",
                f"{len(chunks)} chunks indexed"
            )
            
            return result
            
        except (EmbeddingError, VectorStorageError) as e:
            self.log_error("indexing", e)
            raise AgentError(self.agent_name, str(e))
        except Exception as e:
            self.log_error("processing", e)
            raise AgentError(self.agent_name, str(e))
    
    def search(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Search for similar chunks using a query
        
        Args:
            input_data: Dictionary with:
                - document_id: Document identifier
                - query: Search query text
                - top_k: Number of results to return (default: 5)
        
        Returns:
            Dictionary with search results
            
        Raises:
            AgentError: If search fails
        """
        try:
            # Validate input
            self.validate_input(input_data, ['document_id', 'query'])
            
            document_id = input_data['document_id']
            query = input_data['query']
            top_k = input_data.get('top_k', 5)
            
            self.log_start(f"search in document {document_id}")
            
            # Step 1: Generate query embedding
            query_embedding = self._generate_single_embedding(query)
            
            # Step 2: Load index
            index, id_mapping = self.vector_service.load_index(document_id)
            
            # Step 3: Search
            results = self.vector_service.search(
                index, query_embedding, id_mapping, top_k
            )
            
            result = {
                'document_id': document_id,
                'query': query,
                'results': results,  # List of (chunk_id, similarity_score)
                'results_count': len(results),
                'status': 'success'
            }
            
            self.log_success(
                "search",
                f"found {len(results)} relevant chunks"
            )
            
            return result
            
        except Exception as e:
            self.log_error("search", e)
            raise AgentError(self.agent_name, str(e))
    
    def _chunk_text(self, text: str) -> List[str]:
        """
        Chunk text into smaller pieces
        
        Args:
            text: Full document text
            
        Returns:
            List of text chunks
        """
        self.logger.info("Chunking text")
        
        # Use sentence-based chunking for better semantic preservation
        chunks_with_tokens = self.text_processor.chunk_by_sentences(text)
        
        # Extract just the text (ignore token counts for now)
        chunks = [chunk_text for chunk_text, _ in chunks_with_tokens]
        
        self.logger.info(f"Created {len(chunks)} chunks")
        return chunks
    
    def _generate_embeddings(self, chunks: List[str]) -> List[List[float]]:
        """
        Generate embeddings for all chunks using Gemini
        
        Uses batch processing with rate limiting
        
        Args:
            chunks: List of text chunks
            
        Returns:
            List of embedding vectors
            
        Raises:
            EmbeddingError: If embedding generation fails
        """
        self.logger.info(f"Generating embeddings for {len(chunks)} chunks")
        
        embeddings = []
        
        try:
            for i, chunk in enumerate(chunks):
                # Generate embedding for each chunk using new SDK
                response = self.client.models.embed_content(
                    model=self.embedding_model,
                    contents=chunk
                )
                
                embeddings.append(response.embeddings[0].values)
                
                # Rate limiting: small delay between requests
                if i < len(chunks) - 1:
                    time.sleep(0.1)
                
                if (i + 1) % 10 == 0:
                    self.logger.info(f"Processed {i + 1}/{len(chunks)} chunks")
            
            self.logger.info(f"Completed embedding generation for {len(chunks)} chunks")
            return embeddings
            
        except Exception as e:
            self.logger.error(f"Embedding generation failed: {e}")
            raise EmbeddingError(f"Failed to generate embeddings: {str(e)}")
    
    def _generate_single_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text using Gemini
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
            
        Raises:
            EmbeddingError: If embedding generation fails
        """
        try:
            response = self.client.models.embed_content(
                model=self.embedding_model,
                contents=text
            )
            
            return response.embeddings[0].values
            
        except Exception as e:
            self.logger.error(f"Embedding generation failed: {e}")
            raise EmbeddingError(f"Failed to generate embedding: {str(e)}")
