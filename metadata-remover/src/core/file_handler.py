"""
File handling utilities for the metadata remover
"""
import os
import shutil
import mimetypes
from pathlib import Path
from typing import List, Optional


class FileHandler:
    """Handles file operations for metadata removal"""
    
    def __init__(self):
        """Initialize file handler"""
        mimetypes.init()
    
    def validate_file(self, file_path: str) -> bool:
        """Validate that file exists and is accessible"""
        if not os.path.exists(file_path):
            return False
        
        if not os.path.isfile(file_path):
            return False
        
        if not os.access(file_path, os.R_OK):
            return False
        
        return True
    
    def is_file_locked(self, file_path: str) -> bool:
        """Check if file is locked by another process"""
        if not os.path.exists(file_path):
            return False
        
        try:
            # Try to open file in exclusive mode
            with open(file_path, 'r+b') as f:
                pass
            return False
        except (IOError, PermissionError):
            return True
    
    def get_file_size(self, file_path: str) -> int:
        """Get file size in bytes"""
        if not os.path.exists(file_path):
            return 0
        return os.path.getsize(file_path)
    
    def get_mime_type(self, file_path: str) -> Optional[str]:
        """Get MIME type of file"""
        mime_type, _ = mimetypes.guess_type(file_path)
        return mime_type
    
    def create_backup(self, file_path: str, backup_dir: Optional[str] = None) -> str:
        """Create a backup of the file"""
        if backup_dir:
            os.makedirs(backup_dir, exist_ok=True)
            backup_path = os.path.join(backup_dir, f"{os.path.basename(file_path)}.original")
        else:
            backup_path = f"{file_path}.original"
        
        shutil.copy2(file_path, backup_path)
        return backup_path
    
    def restore_backup(self, file_path: str, backup_path: str) -> bool:
        """Restore file from backup"""
        try:
            if os.path.exists(backup_path):
                shutil.copy2(backup_path, file_path)
                return True
            return False
        except Exception:
            return False
    
    def delete_backup(self, backup_path: str) -> bool:
        """Delete backup file"""
        try:
            if os.path.exists(backup_path):
                os.remove(backup_path)
                return True
            return False
        except Exception:
            return False
    
    def get_files_from_directory(self, directory: str, 
                                 recursive: bool = False,
                                 extensions: Optional[List[str]] = None) -> List[str]:
        """Get all files from directory matching criteria"""
        files = []
        
        if recursive:
            for root, _, filenames in os.walk(directory):
                for filename in filenames:
                    file_path = os.path.join(root, filename)
                    if self._should_include_file(file_path, extensions):
                        files.append(file_path)
        else:
            for item in os.listdir(directory):
                file_path = os.path.join(directory, item)
                if os.path.isfile(file_path):
                    if self._should_include_file(file_path, extensions):
                        files.append(file_path)
        
        return files
    
    def _should_include_file(self, file_path: str, extensions: Optional[List[str]]) -> bool:
        """Check if file should be included based on extension filter"""
        if not extensions:
            return True
        
        ext = Path(file_path).suffix.lower()
        return ext in [e.lower() if e.startswith('.') else f'.{e.lower()}' for e in extensions]
    
    def ensure_output_directory(self, output_dir: str) -> bool:
        """Ensure output directory exists"""
        try:
            os.makedirs(output_dir, exist_ok=True)
            return True
        except Exception:
            return False
    
    def get_safe_filename(self, file_path: str) -> str:
        """Get a safe filename for output"""
        filename = os.path.basename(file_path)
        # Remove any special characters
        safe_name = "".join(c for c in filename if c.isalnum() or c in (' ', '.', '_', '-'))
        return safe_name
    
    def format_file_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"
