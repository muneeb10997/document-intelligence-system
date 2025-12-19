"""
Ingestion Agent
Responsible for file parsing, text extraction, and data cleanup
"""
from typing import Dict, Any
from pathlib import Path

from app.agents.base_agent import BaseAgent
from app.services import OCRService
from app.utils.exceptions import AgentError, OCRError


class IngestionAgent(BaseAgent):
    """
    Ingestion Agent - First agent in the pipeline
    
    Responsibilities:
    1. Accept file path and metadata
    2. Extract text from documents (PDF/Image)
    3. Clean and validate extracted text
    4. Return structured text data
    
    Input:
        - file_path: Path to document file
        - file_type: File extension (pdf, png, jpg, jpeg)
        - document_id: Unique document identifier
    
    Output:
        - text: Full extracted text
        - pages: List of page texts with metadata
        - page_count: Number of pages
        - character_count: Total characters extracted
        - word_count: Approximate word count
    """
    
    def __init__(self, ocr_service: OCRService):
        """
        Initialize Ingestion Agent
        
        Args:
            ocr_service: OCR service instance for text extraction
        """
        super().__init__("IngestionAgent")
        self.ocr_service = ocr_service
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process document and extract text
        
        Args:
            input_data: Dictionary with:
                - file_path: Path to document
                - file_type: File extension
                - document_id: Document identifier
        
        Returns:
            Dictionary with extracted text and metadata
            
        Raises:
            AgentError: If processing fails
        """
        try:
            # Validate input
            self.validate_input(input_data, ['file_path', 'file_type', 'document_id'])
            
            file_path = input_data['file_path']
            file_type = input_data['file_type']
            document_id = input_data['document_id']
            
            self.log_start(f"text extraction for document {document_id}")
            
            # Step 1: Extract text using OCR service
            extraction_result = self._extract_text(file_path, file_type)
            
            # Step 2: Clean extracted text
            cleaned_text = self._clean_text(extraction_result['text'])
            
            # Step 3: Calculate statistics
            stats = self._calculate_stats(cleaned_text)
            
            # Step 4: Prepare output
            result = {
                'document_id': document_id,
                'text': cleaned_text,
                'pages': extraction_result['pages'],
                'page_count': extraction_result['page_count'],
                'character_count': stats['character_count'],
                'word_count': stats['word_count'],
                'status': 'success'
            }
            
            self.log_success(
                "text extraction",
                f"{stats['word_count']} words from {extraction_result['page_count']} pages"
            )
            
            return result
            
        except OCRError as e:
            self.log_error("text extraction", e)
            raise AgentError(self.agent_name, f"OCR failed: {str(e)}")
        except Exception as e:
            self.log_error("processing", e)
            raise AgentError(self.agent_name, str(e))
    
    def _extract_text(self, file_path: str, file_type: str) -> Dict[str, Any]:
        """
        Extract text from document using OCR service
        
        Args:
            file_path: Path to document
            file_type: File extension
            
        Returns:
            Dictionary with extracted text and pages
        """
        self.logger.info(f"Extracting text from {file_type} file")
        
        result = self.ocr_service.extract_text(file_path, file_type)
        
        # Validate extraction result
        if not result.get('text') or len(result['text'].strip()) == 0:
            raise OCRError("No text extracted from document")
        
        return result
    
    def _clean_text(self, text: str) -> str:
        """
        Clean extracted text
        
        Removes:
        - Excessive whitespace
        - Control characters
        - Empty lines
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        import re
        
        # Remove control characters (except newlines and tabs)
        text = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f-\x9f]', '', text)
        
        # Replace multiple spaces with single space
        text = re.sub(r' +', ' ', text)
        
        # Replace multiple newlines with double newline
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
        
        # Remove leading/trailing whitespace from each line
        lines = [line.strip() for line in text.split('\n')]
        text = '\n'.join(lines)
        
        # Remove empty lines at start and end
        text = text.strip()
        
        return text
    
    def _calculate_stats(self, text: str) -> Dict[str, int]:
        """
        Calculate text statistics
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with statistics
        """
        character_count = len(text)
        
        # Approximate word count (split by whitespace)
        word_count = len(text.split())
        
        return {
            'character_count': character_count,
            'word_count': word_count
        }
    
    def validate_document(self, file_path: str) -> bool:
        """
        Validate that document file exists and is readable
        
        Args:
            file_path: Path to document
            
        Returns:
            True if valid, False otherwise
        """
        path = Path(file_path)
        return path.exists() and path.is_file()
