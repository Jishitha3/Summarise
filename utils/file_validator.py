import os
import tempfile
import logging
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)

class FileValidator:
    """Validate uploaded files for processing"""
    
    SUPPORTED_FORMATS = ['mp3', 'wav', 'm4a', 'flac', 'ogg', 'aac']
    MAX_FILE_SIZE = 25 * 1024 * 1024  # 25MB (OpenAI Whisper limit)
    
    def __init__(self):
        """Initialize the file validator"""
        logger.info("FileValidator initialized")
    
    def validate_uploaded_file(self, uploaded_file) -> bool:
        """
        Validate an uploaded file from Streamlit
        
        Args:
            uploaded_file: Streamlit UploadedFile object
        
        Returns:
            True if valid, False otherwise
        """
        try:
            # Check if file exists
            if uploaded_file is None:
                logger.error("No file uploaded")
                return False
            
            # Check file extension
            file_extension = uploaded_file.name.split('.')[-1].lower()
            if file_extension not in self.SUPPORTED_FORMATS:
                logger.error(f"Unsupported file format: {file_extension}")
                return False
            
            # Check file size
            file_size = len(uploaded_file.getvalue())
            if file_size > self.MAX_FILE_SIZE:
                logger.error(f"File too large: {file_size} bytes (max: {self.MAX_FILE_SIZE})")
                return False
            
            # Check if file is not empty
            if file_size == 0:
                logger.error("Empty file uploaded")
                return False
            
            logger.info(f"File validation passed: {uploaded_file.name}")
            return True
            
        except Exception as e:
            logger.error(f"File validation failed: {str(e)}")
            return False
    
    def get_file_info(self, uploaded_file) -> Dict[str, Any]:
        """
        Get information about uploaded file
        
        Args:
            uploaded_file: Streamlit UploadedFile object
        
        Returns:
            Dictionary with file information
        """
        try:
            file_size = len(uploaded_file.getvalue())
            file_extension = uploaded_file.name.split('.')[-1].lower()
            
            return {
                "name": uploaded_file.name,
                "size_bytes": file_size,
                "size_mb": round(file_size / (1024 * 1024), 2),
                "format": file_extension,
                "type": uploaded_file.type if hasattr(uploaded_file, 'type') else 'unknown'
            }
            
        except Exception as e:
            logger.error(f"Failed to get file info: {str(e)}")
            return {}
    
    def save_uploaded_file(self, uploaded_file, temp_dir: Optional[str] = None) -> str:
        """
        Save uploaded file to temporary location
        
        Args:
            uploaded_file: Streamlit UploadedFile object
            temp_dir: Optional temporary directory path
        
        Returns:
            Path to saved temporary file
        """
        try:
            if temp_dir is None:
                temp_dir = tempfile.gettempdir()
            
            # Create temporary file with original extension
            file_extension = uploaded_file.name.split('.')[-1].lower()
            temp_file = tempfile.NamedTemporaryFile(
                delete=False,
                suffix=f".{file_extension}",
                dir=temp_dir
            )
            
            # Write file content
            temp_file.write(uploaded_file.getvalue())
            temp_file.close()
            
            logger.info(f"File saved to: {temp_file.name}")
            return temp_file.name
            
        except Exception as e:
            logger.error(f"Failed to save uploaded file: {str(e)}")
            raise Exception(f"Failed to save file: {str(e)}")
    
    def validate_file_content(self, file_path: str) -> Dict[str, Any]:
        """
        Validate file content and metadata
        
        Args:
            file_path: Path to file
        
        Returns:
            Dictionary with validation results
        """
        validation = {
            "is_valid": False,
            "errors": [],
            "warnings": [],
            "file_info": {}
        }
        
        try:
            # Check if file exists
            if not os.path.exists(file_path):
                validation["errors"].append("File does not exist")
                return validation
            
            # Get basic file info
            file_size = os.path.getsize(file_path)
            file_extension = file_path.split('.')[-1].lower()
            
            validation["file_info"] = {
                "path": file_path,
                "size_bytes": file_size,
                "size_mb": round(file_size / (1024 * 1024), 2),
                "format": file_extension
            }
            
            # Validate file size
            if file_size > self.MAX_FILE_SIZE:
                validation["errors"].append(
                    f"File too large: {file_size / (1024*1024):.2f}MB "
                    f"(max: {self.MAX_FILE_SIZE / (1024*1024):.0f}MB)"
                )
            
            # Validate file format
            if file_extension not in self.SUPPORTED_FORMATS:
                validation["errors"].append(
                    f"Unsupported format: {file_extension} "
                    f"(supported: {', '.join(self.SUPPORTED_FORMATS)})"
                )
            
            # Check if file is empty
            if file_size == 0:
                validation["errors"].append("File is empty")
            
            # Add warnings for large files
            if file_size > (10 * 1024 * 1024):  # 10MB
                validation["warnings"].append(
                    f"Large file ({file_size / (1024*1024):.2f}MB) may take longer to process"
                )
            
            # Mark as valid if no errors
            validation["is_valid"] = len(validation["errors"]) == 0
            
            return validation
            
        except Exception as e:
            logger.error(f"File content validation failed: {str(e)}")
            validation["errors"].append(f"Validation failed: {str(e)}")
            return validation
    
    def cleanup_file(self, file_path: str) -> None:
        """
        Remove temporary file
        
        Args:
            file_path: Path to file to remove
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Cleaned up file: {file_path}")
        except Exception as e:
            logger.error(f"Failed to cleanup file {file_path}: {str(e)}")
    
    def get_supported_formats(self) -> List[str]:
        """Get list of supported file formats"""
        return self.SUPPORTED_FORMATS.copy()
    
    def get_max_file_size_mb(self) -> float:
        """Get maximum file size in MB"""
        return self.MAX_FILE_SIZE / (1024 * 1024)
    
    def format_file_size(self, size_bytes: int) -> str:
        """
        Format file size in human readable format
        
        Args:
            size_bytes: File size in bytes
        
        Returns:
            Formatted size string
        """
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
        else:
            return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"
