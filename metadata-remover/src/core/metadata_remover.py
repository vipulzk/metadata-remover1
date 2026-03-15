"""
Core metadata removal engine supporting multiple file formats
"""
import os
import shutil
import mimetypes
from pathlib import Path
from typing import Dict, List, Optional, Callable
from PIL import Image
from PIL.ExifTags import TAGS
import pikepdf
from mutagen import File as MutagenFile
from docx import Document
from pptx import Presentation
from openpyxl import load_workbook


class MetadataRemover:
    """Main class for removing metadata from various file types"""
    
    SUPPORTED_FORMATS = {
        'image': ['.jpg', '.jpeg', '.png', '.tiff', '.tif', '.webp', '.heic', '.bmp'],
        'document': ['.pdf', '.docx', '.xlsx', '.pptx'],
        'audio': ['.mp3', '.flac', '.m4a', '.ogg', '.wav'],
        'video': ['.mp4', '.avi', '.mov', '.mkv', '.webm']
    }
    
    def __init__(self):
        """Initialize the metadata remover"""
        self.processed_files = []
        self.errors = []
        
    def get_file_type(self, file_path: str) -> Optional[str]:
        """Determine the file type category"""
        ext = Path(file_path).suffix.lower()
        
        for category, extensions in self.SUPPORTED_FORMATS.items():
            if ext in extensions:
                return category
        return None
    
    def is_supported(self, file_path: str) -> bool:
        """Check if file format is supported"""
        return self.get_file_type(file_path) is not None
    
    def extract_metadata(self, file_path: str) -> Dict[str, any]:
        """Extract metadata from a file"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_type = self.get_file_type(file_path)
        
        if file_type == 'image':
            return self._extract_image_metadata(file_path)
        elif file_type == 'document':
            return self._extract_document_metadata(file_path)
        elif file_type == 'audio':
            return self._extract_audio_metadata(file_path)
        elif file_type == 'video':
            return self._extract_video_metadata(file_path)
        else:
            return {}
    
    def _extract_image_metadata(self, file_path: str) -> Dict[str, any]:
        """Extract EXIF and other metadata from images"""
        metadata = {}
        
        try:
            image = Image.open(file_path)
            
            # Extract EXIF data
            exif_data = image._getexif()
            if exif_data:
                for tag_id, value in exif_data.items():
                    tag = TAGS.get(tag_id, tag_id)
                    metadata[tag] = str(value)
            
            # Extract general info
            if hasattr(image, 'info'):
                for key, value in image.info.items():
                    if key not in metadata:
                        metadata[key] = str(value)
            
            image.close()
        except Exception as e:
            metadata['error'] = str(e)
        
        return metadata
    
    def _extract_document_metadata(self, file_path: str) -> Dict[str, any]:
        """Extract metadata from documents"""
        ext = Path(file_path).suffix.lower()
        metadata = {}
        
        try:
            if ext == '.pdf':
                with pikepdf.open(file_path) as pdf:
                    if pdf.docinfo:
                        for key, value in pdf.docinfo.items():
                            metadata[str(key)] = str(value)
            
            elif ext == '.docx':
                doc = Document(file_path)
                core_props = doc.core_properties
                
                props = ['author', 'category', 'comments', 'content_status', 
                        'created', 'identifier', 'keywords', 'language',
                        'last_modified_by', 'modified', 'revision', 
                        'subject', 'title', 'version']
                
                for prop in props:
                    value = getattr(core_props, prop, None)
                    if value:
                        metadata[prop] = str(value)
            
            elif ext == '.xlsx':
                wb = load_workbook(file_path)
                props = wb.properties
                
                prop_attrs = ['creator', 'title', 'subject', 'description',
                             'keywords', 'category', 'comments', 'lastModifiedBy',
                             'created', 'modified', 'revision']
                
                for attr in prop_attrs:
                    value = getattr(props, attr, None)
                    if value:
                        metadata[attr] = str(value)
                
                wb.close()
            
            elif ext == '.pptx':
                prs = Presentation(file_path)
                core_props = prs.core_properties
                
                props = ['author', 'category', 'comments', 'content_status',
                        'created', 'identifier', 'keywords', 'language',
                        'last_modified_by', 'modified', 'revision',
                        'subject', 'title', 'version']
                
                for prop in props:
                    value = getattr(core_props, prop, None)
                    if value:
                        metadata[prop] = str(value)
        
        except Exception as e:
            metadata['error'] = str(e)
        
        return metadata
    
    def _extract_audio_metadata(self, file_path: str) -> Dict[str, any]:
        """Extract metadata from audio files"""
        metadata = {}
        
        try:
            audio = MutagenFile(file_path)
            if audio and audio.tags:
                for key, value in audio.tags.items():
                    metadata[str(key)] = str(value)
        except Exception as e:
            metadata['error'] = str(e)
        
        return metadata
    
    def _extract_video_metadata(self, file_path: str) -> Dict[str, any]:
        """Extract metadata from video files"""
        # Using mutagen as it supports some video formats
        return self._extract_audio_metadata(file_path)
    
    def remove_metadata(self, file_path: str, backup: bool = True, 
                       output_dir: Optional[str] = None) -> bool:
        """Remove metadata from a file"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            # Create backup if requested
            if backup:
                backup_path = f"{file_path}.original"
                shutil.copy2(file_path, backup_path)
            
            file_type = self.get_file_type(file_path)
            
            if file_type == 'image':
                success = self._remove_image_metadata(file_path, output_dir)
            elif file_type == 'document':
                success = self._remove_document_metadata(file_path, output_dir)
            elif file_type == 'audio':
                success = self._remove_audio_metadata(file_path, output_dir)
            elif file_type == 'video':
                success = self._remove_video_metadata(file_path, output_dir)
            else:
                return False
            
            if success:
                self.processed_files.append(file_path)
            
            return success
            
        except Exception as e:
            self.errors.append({'file': file_path, 'error': str(e)})
            return False
    
    def _remove_image_metadata(self, file_path: str, output_dir: Optional[str] = None) -> bool:
        """Remove metadata from image files"""
        try:
            image = Image.open(file_path)
            
            # Create a new image without metadata
            data = list(image.getdata())
            image_without_exif = Image.new(image.mode, image.size)
            image_without_exif.putdata(data)
            
            # Determine output path
            if output_dir:
                output_path = os.path.join(output_dir, os.path.basename(file_path))
            else:
                output_path = file_path
            
            # Save without metadata
            image_without_exif.save(output_path, quality=95, optimize=True)
            
            image.close()
            image_without_exif.close()
            
            return True
        except Exception as e:
            self.errors.append({'file': file_path, 'error': str(e)})
            return False
    
    def _remove_document_metadata(self, file_path: str, output_dir: Optional[str] = None) -> bool:
        """Remove metadata from document files"""
        ext = Path(file_path).suffix.lower()
        
        try:
            if ext == '.pdf':
                return self._remove_pdf_metadata(file_path, output_dir)
            elif ext == '.docx':
                return self._remove_docx_metadata(file_path, output_dir)
            elif ext == '.xlsx':
                return self._remove_xlsx_metadata(file_path, output_dir)
            elif ext == '.pptx':
                return self._remove_pptx_metadata(file_path, output_dir)
            
            return False
        except Exception as e:
            self.errors.append({'file': file_path, 'error': str(e)})
            return False
    
    def _remove_pdf_metadata(self, file_path: str, output_dir: Optional[str] = None) -> bool:
        """Remove metadata from PDF files"""
        try:
            output_path = os.path.join(output_dir, os.path.basename(file_path)) if output_dir else file_path
            temp_path = f"{file_path}.tmp"
            
            with pikepdf.open(file_path) as pdf:
                # Remove metadata
                with pdf.open_metadata() as meta:
                    meta.clear()
                
                # Remove document info
                pdf.docinfo.clear()
                
                pdf.save(temp_path)
            
            # Replace original
            shutil.move(temp_path, output_path)
            return True
        except Exception as e:
            self.errors.append({'file': file_path, 'error': str(e)})
            return False
    
    def _remove_docx_metadata(self, file_path: str, output_dir: Optional[str] = None) -> bool:
        """Remove metadata from DOCX files"""
        try:
            doc = Document(file_path)
            core_props = doc.core_properties
            
            # Clear all properties
            core_props.author = ''
            core_props.category = ''
            core_props.comments = ''
            core_props.content_status = ''
            core_props.identifier = ''
            core_props.keywords = ''
            core_props.language = ''
            core_props.last_modified_by = ''
            core_props.subject = ''
            core_props.title = ''
            core_props.version = ''
            
            output_path = os.path.join(output_dir, os.path.basename(file_path)) if output_dir else file_path
            doc.save(output_path)
            
            return True
        except Exception as e:
            self.errors.append({'file': file_path, 'error': str(e)})
            return False
    
    def _remove_xlsx_metadata(self, file_path: str, output_dir: Optional[str] = None) -> bool:
        """Remove metadata from XLSX files"""
        try:
            wb = load_workbook(file_path)
            props = wb.properties
            
            # Clear all properties
            props.creator = ''
            props.title = ''
            props.subject = ''
            props.description = ''
            props.keywords = ''
            props.category = ''
            props.comments = ''
            props.lastModifiedBy = ''
            
            output_path = os.path.join(output_dir, os.path.basename(file_path)) if output_dir else file_path
            wb.save(output_path)
            wb.close()
            
            return True
        except Exception as e:
            self.errors.append({'file': file_path, 'error': str(e)})
            return False
    
    def _remove_pptx_metadata(self, file_path: str, output_dir: Optional[str] = None) -> bool:
        """Remove metadata from PPTX files"""
        try:
            prs = Presentation(file_path)
            core_props = prs.core_properties
            
            # Clear all properties
            core_props.author = ''
            core_props.category = ''
            core_props.comments = ''
            core_props.content_status = ''
            core_props.identifier = ''
            core_props.keywords = ''
            core_props.language = ''
            core_props.last_modified_by = ''
            core_props.subject = ''
            core_props.title = ''
            
            output_path = os.path.join(output_dir, os.path.basename(file_path)) if output_dir else file_path
            prs.save(output_path)
            
            return True
        except Exception as e:
            self.errors.append({'file': file_path, 'error': str(e)})
            return False
    
    def _remove_audio_metadata(self, file_path: str, output_dir: Optional[str] = None) -> bool:
        """Remove metadata from audio files"""
        try:
            audio = MutagenFile(file_path)
            if audio and audio.tags:
                audio.delete()
                audio.save()
            
            return True
        except Exception as e:
            self.errors.append({'file': file_path, 'error': str(e)})
            return False
    
    def _remove_video_metadata(self, file_path: str, output_dir: Optional[str] = None) -> bool:
        """Remove metadata from video files"""
        # Using mutagen for basic video metadata removal
        return self._remove_audio_metadata(file_path, output_dir)
    
    def batch_process(self, file_list: List[str], backup: bool = True, 
                     output_dir: Optional[str] = None,
                     progress_callback: Optional[Callable[[int, int, str], None]] = None) -> Dict:
        """Process multiple files and track progress"""
        total = len(file_list)
        processed = 0
        successful = 0
        failed = 0
        
        for i, file_path in enumerate(file_list):
            if progress_callback:
                progress_callback(i + 1, total, file_path)
            
            if self.remove_metadata(file_path, backup, output_dir):
                successful += 1
            else:
                failed += 1
            
            processed += 1
        
        return {
            'total': total,
            'processed': processed,
            'successful': successful,
            'failed': failed,
            'errors': self.errors
        }
    
    def verify_removal(self, file_path: str) -> bool:
        """Verify that metadata has been removed"""
        metadata = self.extract_metadata(file_path)
        
        # Check if metadata is empty or only contains non-sensitive data
        sensitive_keys = ['GPS', 'GPSInfo', 'DateTime', 'DateTimeOriginal', 
                         'DateTimeDigitized', 'Make', 'Model', 'Software',
                         'Artist', 'Copyright', 'Author', 'Creator']
        
        for key in metadata.keys():
            if any(sensitive in str(key) for sensitive in sensitive_keys):
                return False
        
        return True
    
    def get_statistics(self) -> Dict:
        """Get processing statistics"""
        return {
            'processed_files': len(self.processed_files),
            'errors': len(self.errors),
            'error_details': self.errors
        }
