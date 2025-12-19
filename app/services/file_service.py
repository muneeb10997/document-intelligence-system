"""
File Service
Handles file upload, validation, and storage operations
"""
import os
import uuid
from pathlib import Path
from werkzeug.utils import secure_filename
from werkzeug.datastructures import FileStorage
from typing import Tuple

from app.utils.exceptions import FileValidationError


class FileService:
    """
    Service for handling file operations
    
    Responsibilities:
    - Validate uploaded files
    - Save files to storage
    - Retrieve file paths
    - Delete files
    """
    
    def __init__(self, upload_folder: Path, allowed_extensions: set, max_file_size: int):
        """
        Initialize file service
        
        Args:
            upload_folder: Path to upload directory
            allowed_extensions: Set of allowed file extensions
            max_file_size: Maximum file size in bytes
        """
        self.upload_folder = upload_folder
        self.allowed_extensions = allowed_extensions
        self.max_file_size = max_file_size
        
        # Ensure upload folder exists
        self.upload_folder.mkdir(parents=True, exist_ok=True)
    
    def validate_file(self, file: FileStorage) -> None:
        """
        Validate uploaded file
        
        Args:
            file: Uploaded file object
            
        Raises:
            FileValidationError: If validation fails
        """
        # Check if file exists
        if not file or file.filename == '':
            raise FileValidationError("No file provided")
        
        # Check file extension
        if not self._allowed_file(file.filename):
            raise FileValidationError(
                f"File type not allowed. Allowed types: {', '.join(self.allowed_extensions)}"
            )
        
        # Check file size (if possible)
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)  # Reset file pointer
        
        if file_size > self.max_file_size:
            max_size_mb = self.max_file_size / (1024 * 1024)
            raise FileValidationError(
                f"File too large. Maximum size: {max_size_mb:.1f}MB"
            )
        
        if file_size == 0:
            raise FileValidationError("File is empty")
    
    def save_file(self, file: FileStorage) -> Tuple[str, str, int, str]:
        """
        Save uploaded file to storage
        
        Args:
            file: Uploaded file object
            
        Returns:
            Tuple of (document_id, file_path, file_size, file_type)
            
        Raises:
            FileValidationError: If file validation fails
        """
        # Validate file
        self.validate_file(file)
        
        # Generate unique document ID
        document_id = str(uuid.uuid4())
        
        # Secure filename
        original_filename = secure_filename(file.filename)
        file_extension = self._get_file_extension(original_filename)
        
        # Create unique filename: {document_id}.{extension}
        filename = f"{document_id}.{file_extension}"
        file_path = self.upload_folder / filename
        
        # Save file
        file.save(str(file_path))
        
        # Get file size
        file_size = file_path.stat().st_size
        
        return document_id, str(file_path), file_size, file_extension
    
    def get_file_path(self, document_id: str, file_type: str) -> Path:
        """
        Get file path for a document
        
        Args:
            document_id: Document ID
            file_type: File extension
            
        Returns:
            Path to file
        """
        filename = f"{document_id}.{file_type}"
        return self.upload_folder / filename
    
    def delete_file(self, file_path: str) -> bool:
        """
        Delete file from storage
        
        Args:
            file_path: Path to file
            
        Returns:
            True if deleted, False if file doesn't exist
        """
        path = Path(file_path)
        if path.exists():
            path.unlink()
            return True
        return False
    
    def _allowed_file(self, filename: str) -> bool:
        """
        Check if file extension is allowed
        
        Args:
            filename: Name of file
            
        Returns:
            True if allowed, False otherwise
        """
        return '.' in filename and \
               self._get_file_extension(filename) in self.allowed_extensions
    
    def _get_file_extension(self, filename: str) -> str:
        """
        Get file extension from filename
        
        Args:
            filename: Name of file
            
        Returns:
            File extension (lowercase)
        """
        return filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
