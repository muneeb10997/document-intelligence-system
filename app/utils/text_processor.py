"""
Text Processing Utilities
Handles text chunking and preprocessing
"""
import re
import tiktoken
from typing import List, Tuple


class TextProcessor:
    """
    Handles text preprocessing and chunking
    
    Uses tiktoken for accurate token counting (same as OpenAI)
    """
    
    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 50):
        """
        Initialize text processor
        
        Args:
            chunk_size: Maximum tokens per chunk
            chunk_overlap: Number of overlapping tokens between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        # Use cl100k_base encoding (used by text-embedding-3-small)
        self.encoding = tiktoken.get_encoding("cl100k_base")
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text
        
        Args:
            text: Raw text to clean
            
        Returns:
            Cleaned text
        """
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s.,!?;:()\-\'"]+', '', text)
        
        # Remove multiple consecutive punctuation
        text = re.sub(r'([.,!?;:]){2,}', r'\1', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text
    
    def count_tokens(self, text: str) -> int:
        """
        Count tokens in text using tiktoken
        
        Args:
            text: Text to count tokens
            
        Returns:
            Number of tokens
        """
        return len(self.encoding.encode(text))
    
    def chunk_text(self, text: str) -> List[Tuple[str, int]]:
        """
        Split text into overlapping chunks
        
        Args:
            text: Text to chunk
            
        Returns:
            List of tuples (chunk_text, token_count)
        """
        # Clean text first
        text = self.clean_text(text)
        
        # Encode text to tokens
        tokens = self.encoding.encode(text)
        
        chunks = []
        start = 0
        
        while start < len(tokens):
            # Get chunk tokens
            end = start + self.chunk_size
            chunk_tokens = tokens[start:end]
            
            # Decode back to text
            chunk_text = self.encoding.decode(chunk_tokens)
            
            # Store chunk with token count
            chunks.append((chunk_text, len(chunk_tokens)))
            
            # Move start position (with overlap)
            start += self.chunk_size - self.chunk_overlap
        
        return chunks
    
    def chunk_by_sentences(self, text: str) -> List[Tuple[str, int]]:
        """
        Alternative chunking method: split by sentences, then group into chunks
        Better preserves semantic meaning
        
        Args:
            text: Text to chunk
            
        Returns:
            List of tuples (chunk_text, token_count)
        """
        # Clean text
        text = self.clean_text(text)
        
        # Split into sentences (simple regex)
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        chunks = []
        current_chunk = []
        current_tokens = 0
        
        for sentence in sentences:
            sentence_tokens = self.count_tokens(sentence)
            
            # If adding this sentence exceeds chunk size
            if current_tokens + sentence_tokens > self.chunk_size and current_chunk:
                # Save current chunk
                chunk_text = ' '.join(current_chunk)
                chunks.append((chunk_text, current_tokens))
                
                # Start new chunk with overlap
                # Keep last few sentences for context
                overlap_sentences = current_chunk[-2:] if len(current_chunk) >= 2 else current_chunk
                current_chunk = overlap_sentences + [sentence]
                current_tokens = sum(self.count_tokens(s) for s in current_chunk)
            else:
                # Add sentence to current chunk
                current_chunk.append(sentence)
                current_tokens += sentence_tokens
        
        # Add final chunk
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            chunks.append((chunk_text, current_tokens))
        
        return chunks
    
    def extract_keywords(self, text: str, top_n: int = 10) -> List[str]:
        """
        Extract simple keywords from text (for future use)
        
        Args:
            text: Text to extract keywords from
            top_n: Number of top keywords to return
            
        Returns:
            List of keywords
        """
        # Simple keyword extraction: most common words (excluding stopwords)
        stopwords = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
            'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
            'would', 'should', 'could', 'may', 'might', 'must', 'can', 'this',
            'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they'
        }
        
        # Extract words
        words = re.findall(r'\b[a-z]{3,}\b', text.lower())
        
        # Filter stopwords and count
        word_freq = {}
        for word in words:
            if word not in stopwords:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Sort by frequency
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        
        return [word for word, _ in sorted_words[:top_n]]


# Convenience function
def create_text_processor(chunk_size: int = 512, chunk_overlap: int = 50) -> TextProcessor:
    """
    Factory function to create TextProcessor instance
    
    Args:
        chunk_size: Maximum tokens per chunk
        chunk_overlap: Number of overlapping tokens
        
    Returns:
        TextProcessor instance
    """
    return TextProcessor(chunk_size, chunk_overlap)
