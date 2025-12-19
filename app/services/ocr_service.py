"""
OCR Service
Handles text extraction from PDFs and images using PyMuPDF and Pytesseract
"""
import fitz  # PyMuPDF
import pytesseract
from PIL import Image
from pathlib import Path
from typing import Dict, List
import logging

from app.utils.exceptions import OCRError

logger = logging.getLogger(__name__)


class OCRService:
    """
    Service for extracting text from documents
    
    Responsibilities:
    - Extract text from PDFs (with text layer)
    - Extract text from images using OCR
    - Handle scanned PDFs (convert to images then OCR)
    - Return structured text with page information
    """
    
    def __init__(self, tesseract_path: str = None):
        """
        Initialize OCR service
        
        Args:
            tesseract_path: Path to tesseract executable (optional)
        """
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        
        # Verify tesseract is available
        try:
            pytesseract.get_tesseract_version()
            logger.info("Tesseract OCR initialized successfully")
        except Exception as e:
            logger.warning(f"Tesseract not available: {e}")
    
    def extract_text(self, file_path: str, file_type: str) -> Dict[str, any]:
        """
        Extract text from document based on file type
        
        Args:
            file_path: Path to document file
            file_type: File extension (pdf, png, jpg, jpeg)
            
        Returns:
            Dictionary with:
                - text: Full extracted text
                - pages: List of page texts
                - page_count: Number of pages
                
        Raises:
            OCRError: If text extraction fails
        """
        try:
            if file_type.lower() == 'pdf':
                return self._extract_from_pdf(file_path)
            elif file_type.lower() in ['png', 'jpg', 'jpeg']:
                return self._extract_from_image(file_path)
            else:
                raise OCRError(f"Unsupported file type: {file_type}")
        except OCRError:
            raise
        except Exception as e:
            logger.error(f"Text extraction failed: {e}")
            raise OCRError(f"Failed to extract text: {str(e)}")
    
    def _extract_from_pdf(self, file_path: str) -> Dict[str, any]:
        """
        Extract text from PDF using PyMuPDF
        
        Strategy:
        1. Try to extract text directly (if PDF has text layer)
        2. If no text found, convert pages to images and use OCR
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Dictionary with extracted text and page information
        """
        try:
            doc = fitz.open(file_path)
            pages = []
            full_text = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                
                # Try to extract text directly
                text = page.get_text()
                
                # If page has very little text, it might be scanned
                if len(text.strip()) < 50:
                    logger.info(f"Page {page_num + 1} appears to be scanned, using OCR")
                    text = self._ocr_pdf_page(page)
                
                pages.append({
                    'page_number': page_num + 1,
                    'text': text.strip()
                })
                full_text.append(text.strip())
            
            doc.close()
            
            result = {
                'text': '\n\n'.join(full_text),
                'pages': pages,
                'page_count': len(pages)
            }
            
            logger.info(f"Extracted {len(result['text'])} characters from {len(pages)} pages")
            return result
            
        except Exception as e:
            logger.error(f"PDF extraction failed: {e}")
            raise OCRError(f"Failed to extract text from PDF: {str(e)}")
    
    def _ocr_pdf_page(self, page) -> str:
        """
        Convert PDF page to image and perform OCR
        
        Args:
            page: PyMuPDF page object
            
        Returns:
            Extracted text from page
        """
        try:
            # Render page to image (higher DPI = better quality)
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom for better quality
            
            # Convert to PIL Image
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            
            # Perform OCR
            text = pytesseract.image_to_string(img)
            
            return text
            
        except Exception as e:
            logger.error(f"OCR on PDF page failed: {e}")
            return ""
    
    def _extract_from_image(self, file_path: str) -> Dict[str, any]:
        """
        Extract text from image using Pytesseract
        
        Args:
            file_path: Path to image file
            
        Returns:
            Dictionary with extracted text
        """
        try:
            # Open image
            image = Image.open(file_path)
            
            # Perform OCR
            text = pytesseract.image_to_string(image)
            
            result = {
                'text': text.strip(),
                'pages': [{
                    'page_number': 1,
                    'text': text.strip()
                }],
                'page_count': 1
            }
            
            logger.info(f"Extracted {len(result['text'])} characters from image")
            return result
            
        except Exception as e:
            logger.error(f"Image OCR failed: {e}")
            raise OCRError(f"Failed to extract text from image: {str(e)}")
    
    def get_pdf_metadata(self, file_path: str) -> Dict[str, any]:
        """
        Extract metadata from PDF
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Dictionary with PDF metadata
        """
        try:
            doc = fitz.open(file_path)
            metadata = {
                'page_count': len(doc),
                'title': doc.metadata.get('title', ''),
                'author': doc.metadata.get('author', ''),
                'subject': doc.metadata.get('subject', ''),
                'creator': doc.metadata.get('creator', ''),
                'producer': doc.metadata.get('producer', ''),
                'creation_date': doc.metadata.get('creationDate', ''),
                'modification_date': doc.metadata.get('modDate', '')
            }
            doc.close()
            return metadata
        except Exception as e:
            logger.error(f"Failed to extract PDF metadata: {e}")
            return {}
