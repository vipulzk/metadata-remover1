"""
Custom widgets for the metadata remover application
"""
from PySide6.QtWidgets import (QWidget, QFrame, QLabel, QVBoxLayout, 
                               QListWidget, QListWidgetItem, QTextEdit)
from PySide6.QtCore import Qt, Signal, QMimeData
from PySide6.QtGui import QDragEnterEvent, QDropEvent, QFont, QIcon
import os


class DropZoneWidget(QFrame):
    """Drag and drop zone for files"""
    
    files_dropped = Signal(list)  # Emitted when files are dropped
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("dropZone")
        self.setAcceptDrops(True)
        self.setMinimumHeight(200)
        
        # Setup UI
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        
        # Icon label (we'll use text for now)
        icon_label = QLabel("📁")
        icon_label.setAlignment(Qt.AlignCenter)
        icon_font = QFont()
        icon_font.setPointSize(48)
        icon_label.setFont(icon_font)
        
        # Title label
        title_label = QLabel("Drag & Drop Files Here")
        title_label.setAlignment(Qt.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        
        # Subtitle label
        subtitle_label = QLabel("or click to browse")
        subtitle_label.setObjectName("subtitleLabel")
        subtitle_label.setAlignment(Qt.AlignCenter)
        
        layout.addWidget(icon_label)
        layout.addWidget(title_label)
        layout.addWidget(subtitle_label)
        
        self.setLayout(layout)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """Handle drag enter event"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    
    def dropEvent(self, event: QDropEvent):
        """Handle drop event"""
        files = []
        for url in event.mimeData().urls():
            file_path = url.toLocalFile()
            if os.path.isfile(file_path):
                files.append(file_path)
            elif os.path.isdir(file_path):
                # Add all files from directory
                for root, _, filenames in os.walk(file_path):
                    for filename in filenames:
                        files.append(os.path.join(root, filename))
        
        if files:
            self.files_dropped.emit(files)
        
        event.acceptProposedAction()
    
    def mousePressEvent(self, event):
        """Handle mouse click to open file browser"""
        from PySide6.QtWidgets import QFileDialog
        
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Select Files to Remove Metadata",
            "",
            "All Supported Files (*.jpg *.jpeg *.png *.pdf *.docx *.xlsx *.pptx *.mp3 *.mp4);;All Files (*.*)"
        )
        
        if files:
            self.files_dropped.emit(files)


class FileListWidget(QListWidget):
    """Enhanced list widget for displaying files"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.file_items = {}  # Map file path to list item
    
    def add_file(self, file_path: str, status: str = "Ready"):
        """Add a file to the list"""
        if file_path in self.file_items:
            return  # Already added
        
        item = QListWidgetItem()
        
        # Get file info
        file_name = os.path.basename(file_path)
        file_size = os.path.getsize(file_path)
        size_str = self._format_size(file_size)
        
        # Create display text
        item.setText(f"{file_name}\n{size_str} • {status}")
        item.setData(Qt.UserRole, file_path)
        
        self.addItem(item)
        self.file_items[file_path] = item
    
    def update_file_status(self, file_path: str, status: str):
        """Update the status of a file"""
        if file_path in self.file_items:
            item = self.file_items[file_path]
            file_name = os.path.basename(file_path)
            file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
            size_str = self._format_size(file_size)
            
            item.setText(f"{file_name}\n{size_str} • {status}")
    
    def get_all_files(self):
        """Get all file paths in the list"""
        return list(self.file_items.keys())
    
    def clear_all(self):
        """Clear all items"""
        self.clear()
        self.file_items.clear()
    
    def _format_size(self, size_bytes: int) -> str:
        """Format file size"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"


class MetadataViewer(QTextEdit):
    """Widget for displaying metadata"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setPlaceholderText("Select a file to view its metadata...")
    
    def display_metadata(self, metadata: dict):
        """Display metadata in formatted view"""
        if not metadata:
            self.setPlainText("No metadata found.")
            return
        
        html = "<div style='font-family: monospace;'>"
        html += "<h3 style='color: #667eea;'>📊 Metadata Information</h3>"
        
        if 'error' in metadata:
            html += f"<p style='color: #e74c3c;'>Error: {metadata['error']}</p>"
        else:
            for key, value in metadata.items():
                html += f"<p><strong>{self._format_key(key)}:</strong> {value}</p>"
        
        html += "</div>"
        self.setHtml(html)
    
    def _format_key(self, key: str) -> str:
        """Format metadata key for display"""
        # Convert camelCase or snake_case to Title Case
        import re
        # Insert space before capital letters
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1 \2', str(key))
        # Insert space before capital letters that follow lowercase
        s2 = re.sub('([a-z0-9])([A-Z])', r'\1 \2', s1)
        # Replace underscores with spaces
        s3 = s2.replace('_', ' ')
        return s3.title()


class StatusPanel(QFrame):
    """Panel for displaying status and progress"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("panel")
        
        layout = QVBoxLayout(self)
        
        self.status_label = QLabel("Ready")
        self.status_label.setAlignment(Qt.AlignCenter)
        
        layout.addWidget(self.status_label)
        self.setLayout(layout)
    
    def set_status(self, status: str):
        """Set status message"""
        self.status_label.setText(status)
    
    def set_processing(self, current: int, total: int, filename: str):
        """Set processing status"""
        percentage = int((current / total) * 100) if total > 0 else 0
        self.status_label.setText(f"Processing {current}/{total} ({percentage}%) - {filename}")
    
    def set_complete(self, successful: int, failed: int):
        """Set completion status"""
        self.status_label.setText(f"✓ Complete: {successful} successful, {failed} failed")
    
    def set_error(self, message: str):
        """Set error status"""
        self.status_label.setText(f"❌ Error: {message}")
