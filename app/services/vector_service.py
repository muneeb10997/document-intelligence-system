"""
Vector Service
Handles FAISS vector storage and similarity search operations
"""
import faiss
import numpy as np
import pickle
from pathlib import Path
from typing import List, Tuple, Dict, Any
import logging

from app.utils.exceptions import VectorStorageError

logger = logging.getLogger(__name__)


class VectorService:
    """
    Service for managing vector embeddings with FAISS
    
    Responsibilities:
    - Create and manage FAISS indices
    - Add embeddings to index
    - Search for similar vectors
    - Save and load indices from disk
    - Maintain mapping between vectors and document chunks
    """
    
    def __init__(self, vector_folder: Path, embedding_dimension: int = 1536):
        """
        Initialize vector service
        
        Args:
            vector_folder: Path to store FAISS indices
            embedding_dimension: Dimension of embeddings (1536 for text-embedding-3-small)
        """
        self.vector_folder = vector_folder
        self.embedding_dimension = embedding_dimension
        
        # Ensure vector folder exists
        self.vector_folder.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Vector service initialized with dimension {embedding_dimension}")
    
    def create_index(self, document_id: str) -> Any:
        """
        Create a new FAISS index for a document
        
        Uses IndexFlatL2 for exact search (good for small to medium datasets)
        
        Args:
            document_id: Unique document identifier
            
        Returns:
            FAISS index object
        """
        try:
            # Create L2 (Euclidean distance) index
            # IndexFlatL2 performs exact search - 100% accurate but slower for large datasets
            index = faiss.IndexFlatL2(self.embedding_dimension)
            
            logger.info(f"Created new FAISS index for document {document_id}")
            return index
            
        except Exception as e:
            logger.error(f"Failed to create FAISS index: {e}")
            raise VectorStorageError(f"Failed to create vector index: {str(e)}")
    
    def add_embeddings(
        self,
        index: Any,
        embeddings: List[List[float]],
        chunk_ids: List[int]
    ) -> Tuple[Any, Dict[int, int]]:
        """
        Add embeddings to FAISS index
        
        Args:
            index: FAISS index object
            embeddings: List of embedding vectors
            chunk_ids: List of chunk IDs corresponding to embeddings
            
        Returns:
            Tuple of (updated_index, id_mapping)
            id_mapping maps FAISS index position to chunk_id
        """
        try:
            # Convert embeddings to numpy array
            embeddings_array = np.array(embeddings, dtype=np.float32)
            
            # Validate dimensions
            if embeddings_array.shape[1] != self.embedding_dimension:
                raise VectorStorageError(
                    f"Embedding dimension mismatch. Expected {self.embedding_dimension}, "
                    f"got {embeddings_array.shape[1]}"
                )
            
            # Add to index
            index.add(embeddings_array)
            
            # Create mapping: FAISS index position -> chunk_id
            # FAISS assigns sequential IDs starting from 0
            start_idx = index.ntotal - len(embeddings)
            id_mapping = {
                start_idx + i: chunk_id 
                for i, chunk_id in enumerate(chunk_ids)
            }
            
            logger.info(f"Added {len(embeddings)} embeddings to index. Total: {index.ntotal}")
            return index, id_mapping
            
        except VectorStorageError:
            raise
        except Exception as e:
            logger.error(f"Failed to add embeddings: {e}")
            raise VectorStorageError(f"Failed to add embeddings to index: {str(e)}")
    
    def search(
        self,
        index: Any,
        query_embedding: List[float],
        id_mapping: Dict[int, int],
        top_k: int = 5
    ) -> List[Tuple[int, float]]:
        """
        Search for similar vectors in index
        
        Args:
            index: FAISS index object
            query_embedding: Query vector
            id_mapping: Mapping from FAISS index to chunk IDs
            top_k: Number of results to return
            
        Returns:
            List of tuples (chunk_id, similarity_score)
            Scores are L2 distances (lower = more similar)
        """
        try:
            # Convert query to numpy array
            query_array = np.array([query_embedding], dtype=np.float32)
            
            # Validate dimension
            if query_array.shape[1] != self.embedding_dimension:
                raise VectorStorageError(
                    f"Query dimension mismatch. Expected {self.embedding_dimension}, "
                    f"got {query_array.shape[1]}"
                )
            
            # Ensure top_k is at least 1
            k = max(1, min(top_k, index.ntotal))
            
            # Search
            distances, indices = index.search(query_array, k)
            
            # Convert to results with chunk IDs
            results = []
            for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
                if idx != -1:  # -1 means no result found
                    chunk_id = id_mapping.get(int(idx))
                    if chunk_id is not None:
                        # Convert L2 distance to similarity score (0-1 range)
                        # Lower distance = higher similarity
                        similarity = 1 / (1 + distance)
                        results.append((chunk_id, float(similarity)))
            
            logger.info(f"Found {len(results)} similar vectors")
            return results
            
        except VectorStorageError:
            raise
        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            raise VectorStorageError(f"Failed to search vectors: {str(e)}")
    
    def save_index(
        self,
        document_id: str,
        index: Any,
        id_mapping: Dict[int, int]
    ) -> str:
        """
        Save FAISS index and ID mapping to disk
        
        Args:
            document_id: Document identifier
            index: FAISS index object
            id_mapping: Mapping from FAISS index to chunk IDs
            
        Returns:
            Path to saved index file
        """
        try:
            # Create paths
            index_path = self.vector_folder / f"{document_id}.index"
            mapping_path = self.vector_folder / f"{document_id}.mapping"
            
            # Save FAISS index
            faiss.write_index(index, str(index_path))
            
            # Save ID mapping
            with open(mapping_path, 'wb') as f:
                pickle.dump(id_mapping, f)
            
            logger.info(f"Saved index for document {document_id}")
            return str(index_path)
            
        except Exception as e:
            logger.error(f"Failed to save index: {e}")
            raise VectorStorageError(f"Failed to save vector index: {str(e)}")
    
    def load_index(self, document_id: str) -> Tuple[Any, Dict[int, int]]:
        """
        Load FAISS index and ID mapping from disk
        
        Args:
            document_id: Document identifier
            
        Returns:
            Tuple of (index, id_mapping)
            
        Raises:
            VectorStorageError: If index files not found
        """
        try:
            # Create paths
            index_path = self.vector_folder / f"{document_id}.index"
            mapping_path = self.vector_folder / f"{document_id}.mapping"
            
            # Check if files exist
            if not index_path.exists():
                raise VectorStorageError(f"Index file not found for document {document_id}")
            if not mapping_path.exists():
                raise VectorStorageError(f"Mapping file not found for document {document_id}")
            
            # Load FAISS index
            index = faiss.read_index(str(index_path))
            
            # Load ID mapping
            with open(mapping_path, 'rb') as f:
                id_mapping = pickle.load(f)
            
            logger.info(f"Loaded index for document {document_id} with {index.ntotal} vectors")
            return index, id_mapping
            
        except VectorStorageError:
            raise
        except Exception as e:
            logger.error(f"Failed to load index: {e}")
            raise VectorStorageError(f"Failed to load vector index: {str(e)}")
    
    def delete_index(self, document_id: str) -> bool:
        """
        Delete FAISS index files from disk
        
        Args:
            document_id: Document identifier
            
        Returns:
            True if deleted, False if files don't exist
        """
        try:
            index_path = self.vector_folder / f"{document_id}.index"
            mapping_path = self.vector_folder / f"{document_id}.mapping"
            
            deleted = False
            
            if index_path.exists():
                index_path.unlink()
                deleted = True
            
            if mapping_path.exists():
                mapping_path.unlink()
                deleted = True
            
            if deleted:
                logger.info(f"Deleted index for document {document_id}")
            
            return deleted
            
        except Exception as e:
            logger.error(f"Failed to delete index: {e}")
            return False
    
    def get_index_stats(self, index: Any) -> Dict[str, Any]:
        """
        Get statistics about FAISS index
        
        Args:
            index: FAISS index object
            
        Returns:
            Dictionary with index statistics
        """
        return {
            'total_vectors': index.ntotal,
            'dimension': index.d,
            'is_trained': index.is_trained
        }
