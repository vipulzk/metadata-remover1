"""
Main application window for the metadata remover
"""
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                               QPushButton, QLabel, QProgressBar, QMenuBar,
                               QMenu, QFileDialog, QMessageBox, QSplitter,
                               QCheckBox, QDialog, QLineEdit, QFormLayout,
                               QDialogButtonBox, QComboBox, QStatusBar)
from PySide6.QtCore import Qt, QThread, Signal, QTimer
from PySide6.QtGui import QAction
import os
from pathlib import Path

from src.ui.widgets import DropZoneWidget, FileListWidget, MetadataViewer, StatusPanel
from src.core.metadata_remover import MetadataRemover
from src.core.file_handler import FileHandler
from src.core.reporter import Reporter
from src.utils.config import Config


class ProcessingThread(QThread):
    """Thread for processing files without blocking UI"""
    
    progress = Signal(int, int, str)  # current, total, filename
    finished = Signal(dict)  # results
    
    def __init__(self, files, metadata_remover, backup, output_dir):
        super().__init__()
        self.files = files
        self.metadata_remover = metadata_remover
        self.backup = backup
        self.output_dir = output_dir
    
    def run(self):
        """Run processing in background"""
        results = self.metadata_remover.batch_process(
            self.files,
            backup=self.backup,
            output_dir=self.output_dir,
            progress_callback=self.progress.emit
        )
        self.finished.emit(results)


class SettingsDialog(QDialog):
    """Settings dialog"""
    
    def __init__(self, config: Config, parent=None):
        super().__init__(parent)
        self.config = config
        self.setWindowTitle("Settings")
        self.setMinimumWidth(500)
        
        layout = QFormLayout(self)
        
        # Backup settings
        self.backup_check = QCheckBox("Create backup of original files")
        self.backup_check.setChecked(self.config.get('backup_enabled', True))
        layout.addRow("Backup:", self.backup_check)
        
        # Output directory
        output_layout = QHBoxLayout()
        self.output_edit = QLineEdit(self.config.get('output_directory', ''))
        self.output_edit.setPlaceholderText("Same as original (in-place)")
        output_btn = QPushButton("Browse...")
        output_btn.clicked.connect(self.browse_output)
        output_layout.addWidget(self.output_edit)
        output_layout.addWidget(output_btn)
        layout.addRow("Output Directory:", output_layout)
        
        # Report settings
        self.report_check = QCheckBox("Generate reports after processing")
        self.report_check.setChecked(self.config.get('generate_reports', True))
        layout.addRow("Reports:", self.report_check)
        
        self.report_format = QComboBox()
        self.report_format.addItems(["HTML", "JSON"])
        current_format = self.config.get('report_format', 'html')
        self.report_format.setCurrentText(current_format.upper())
        layout.addRow("Report Format:", self.report_format)
        
        # Verification
        self.verify_check = QCheckBox("Auto-verify metadata removal")
        self.verify_check.setChecked(self.config.get('auto_verify', True))
        layout.addRow("Verification:", self.verify_check)
        
        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addRow(button_box)
        
        self.setLayout(layout)
    
    def browse_output(self):
        """Browse for output directory"""
        directory = QFileDialog.getExistingDirectory(
            self,
            "Select Output Directory",
            self.output_edit.text()
        )
        if directory:
            self.output_edit.setText(directory)
    
    def get_settings(self):
        """Get settings from dialog"""
        return {
            'backup_enabled': self.backup_check.isChecked(),
            'output_directory': self.output_edit.text(),
            'generate_reports': self.report_check.isChecked(),
            'report_format': self.report_format.currentText().lower(),
            'auto_verify': self.verify_check.isChecked()
        }


class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        
        # Initialize components
        self.config = Config()
        self.metadata_remover = MetadataRemover()
        self.file_handler = FileHandler()
        self.reporter = Reporter()
        self.processing_thread = None
        
        # Setup UI
        self.setup_ui()
        self.setup_menu()
        
        # Restore window size
        width = self.config.get('window_width', 1200)
        height = self.config.get('window_height', 800)
        self.resize(width, height)
    
    def setup_ui(self):
        """Setup the user interface"""
        self.setWindowTitle("Advanced Metadata Remover")
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)
        
        # Header
        header_layout = QVBoxLayout()
        title = QLabel("🔒 Advanced Metadata Remover")
        title.setObjectName("titleLabel")
        subtitle = QLabel("Remove metadata from images, documents, videos, and audio files")
        subtitle.setObjectName("subtitleLabel")
        
        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        main_layout.addLayout(header_layout)
        
        # Drop zone
        self.drop_zone = DropZoneWidget()
        self.drop_zone.files_dropped.connect(self.on_files_dropped)
        main_layout.addWidget(self.drop_zone)
        
        # Splitter for file list and metadata viewer
        splitter = QSplitter(Qt.Horizontal)
        
        # File list panel
        file_panel = QWidget()
        file_layout = QVBoxLayout(file_panel)
        file_layout.setContentsMargins(0, 0, 0, 0)
        
        file_label = QLabel("📋 Files")
        file_label_font = file_label.font()
        file_label_font.setPointSize(12)
        file_label_font.setBold(True)
        file_label.setFont(file_label_font)
        
        self.file_list = FileListWidget()
        self.file_list.itemClicked.connect(self.on_file_selected)
        
        file_layout.addWidget(file_label)
        file_layout.addWidget(self.file_list)
        
        splitter.addWidget(file_panel)
        
        # Metadata viewer panel
        metadata_panel = QWidget()
        metadata_layout = QVBoxLayout(metadata_panel)
        metadata_layout.setContentsMargins(0, 0, 0, 0)
        
        metadata_label = QLabel("📊 Metadata Preview")
        metadata_label.setFont(file_label_font)
        
        self.metadata_viewer = MetadataViewer()
        
        metadata_layout.addWidget(metadata_label)
        metadata_layout.addWidget(self.metadata_viewer)
        
        splitter.addWidget(metadata_panel)
        splitter.setSizes([400, 600])
        
        main_layout.addWidget(splitter)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        main_layout.addWidget(self.progress_bar)
        
        # Action buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)
        
        self.remove_btn = QPushButton("🗑️ Remove Metadata")
        self.remove_btn.clicked.connect(self.remove_metadata)
        self.remove_btn.setEnabled(False)
        self.remove_btn.setMinimumHeight(50)
        
        self.settings_btn = QPushButton("⚙️ Settings")
        self.settings_btn.setObjectName("secondaryButton")
        self.settings_btn.clicked.connect(self.show_settings)
        self.settings_btn.setMinimumHeight(50)
        
        self.clear_btn = QPushButton("Clear List")
        self.clear_btn.setObjectName("secondaryButton")
        self.clear_btn.clicked.connect(self.clear_files)
        self.clear_btn.setMinimumHeight(50)
        
        button_layout.addWidget(self.remove_btn)
        button_layout.addWidget(self.settings_btn)
        button_layout.addWidget(self.clear_btn)
        
        main_layout.addLayout(button_layout)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
    
    def setup_menu(self):
        """Setup menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        add_files_action = QAction("Add Files...", self)
        add_files_action.setShortcut("Ctrl+O")
        add_files_action.triggered.connect(self.add_files)
        file_menu.addAction(add_files_action)
        
        add_folder_action = QAction("Add Folder...", self)
        add_folder_action.triggered.connect(self.add_folder)
        file_menu.addAction(add_folder_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Tools menu
        tools_menu = menubar.addMenu("Tools")
        
        settings_action = QAction("Settings...", self)
        settings_action.setShortcut("Ctrl+,")
        settings_action.triggered.connect(self.show_settings)
        tools_menu.addAction(settings_action)
        
        # Help menu
        help_menu = menubar.addMenu("Help")
        
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def on_files_dropped(self, files):
        """Handle files being dropped"""
        supported_files = []
        unsupported_files = []
        
        for file_path in files:
            if self.metadata_remover.is_supported(file_path):
                supported_files.append(file_path)
                self.file_list.add_file(file_path, "Ready")
            else:
                unsupported_files.append(file_path)
        
        if unsupported_files:
            QMessageBox.warning(
                self,
                "Unsupported Files",
                f"{len(unsupported_files)} file(s) are not supported and were skipped."
            )
        
        if supported_files:
            self.remove_btn.setEnabled(True)
            self.status_bar.showMessage(f"{len(supported_files)} files ready for processing")
    
    def on_file_selected(self, item):
        """Handle file selection to show metadata"""
        file_path = item.data(Qt.UserRole)
        
        try:
            metadata = self.metadata_remover.extract_metadata(file_path)
            self.metadata_viewer.display_metadata(metadata)
        except Exception as e:
            self.metadata_viewer.display_metadata({'error': str(e)})
    
    def add_files(self):
        """Open file dialog to add files"""
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Select Files",
            "",
            "All Supported Files (*.jpg *.jpeg *.png *.pdf *.docx *.xlsx *.pptx *.mp3 *.mp4);;All Files (*.*)"
        )
        
        if files:
            self.on_files_dropped(files)
    
    def add_folder(self):
        """Open folder dialog to add all files from folder"""
        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Folder"
        )
        
        if folder:
            files = self.file_handler.get_files_from_directory(folder, recursive=True)
            self.on_files_dropped(files)
    
    def clear_files(self):
        """Clear file list"""
        self.file_list.clear_all()
        self.metadata_viewer.clear()
        self.metadata_viewer.setPlaceholderText("Select a file to view its metadata...")
        self.remove_btn.setEnabled(False)
        self.status_bar.showMessage("Ready")
    
    def remove_metadata(self):
        """Start metadata removal process"""
        files = self.file_list.get_all_files()
        
        if not files:
            return
        
        # Confirm action
        reply = QMessageBox.question(
            self,
            "Confirm Metadata Removal",
            f"Remove metadata from {len(files)} file(s)?\n\n" +
            ("Backups will be created." if self.config.get('backup_enabled', True) else "No backups will be created."),
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
        
        # Disable buttons
        self.remove_btn.setEnabled(False)
        self.clear_btn.setEnabled(False)
        
        # Show progress bar
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        # Get settings
        backup = self.config.get('backup_enabled', True)
        output_dir = self.config.get('output_directory', '')
        if not output_dir:
            output_dir = None
        
        # Create and start processing thread
        self.processing_thread = ProcessingThread(
            files,
            self.metadata_remover,
            backup,
            output_dir
        )
        self.processing_thread.progress.connect(self.on_progress)
        self.processing_thread.finished.connect(self.on_processing_finished)
        self.processing_thread.start()
    
    def on_progress(self, current, total, filename):
        """Update progress"""
        percentage = int((current / total) * 100)
        self.progress_bar.setValue(percentage)
        self.status_bar.showMessage(f"Processing {current}/{total} - {os.path.basename(filename)}")
        
        # Update file status in list
        self.file_list.update_file_status(filename, "Processing...")
    
    def on_processing_finished(self, results):
        """Handle processing completion"""
        self.progress_bar.setVisible(False)
        self.remove_btn.setEnabled(True)
        self.clear_btn.setEnabled(True)
        
        # Update file statuses
        for file_path in self.file_list.get_all_files():
            # Check if file had error
            has_error = any(err.get('file') == file_path for err in results.get('errors', []))
            status = "Failed" if has_error else "✓ Complete"
            self.file_list.update_file_status(file_path, status)
        
        # Show results
        msg = f"Processing Complete!\n\n"
        msg += f"Total: {results['total']}\n"
        msg += f"Successful: {results['successful']}\n"
        msg += f"Failed: {results['failed']}"
        
        if results['failed'] > 0:
            QMessageBox.warning(self, "Processing Complete", msg)
        else:
            QMessageBox.information(self, "Success", msg)
        
        self.status_bar.showMessage(f"Complete: {results['successful']} successful, {results['failed']} failed")
        
        # Generate report if enabled
        if self.config.get('generate_reports', True):
            self.generate_report(results)
    
    def generate_report(self, results):
        """Generate processing report"""
        report = self.reporter.create_batch_report(results, self.file_list.get_all_files())
        
        # Save report
        format = self.config.get('report_format', 'html')
        timestamp = __import__('datetime').datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if format == 'html':
            report_path = Path.home() / f'metadata_removal_report_{timestamp}.html'
            self.reporter.save_report_html(report, str(report_path))
        else:
            report_path = Path.home() / f'metadata_removal_report_{timestamp}.json'
            self.reporter.save_report_json(report, str(report_path))
        
        # Ask if user wants to open report
        reply = QMessageBox.question(
            self,
            "Report Generated",
            f"Report saved to:\n{report_path}\n\nOpen now?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            import webbrowser
            webbrowser.open(str(report_path))
    
    def show_settings(self):
        """Show settings dialog"""
        dialog = SettingsDialog(self.config, self)
        
        if dialog.exec() == QDialog.Accepted:
            settings = dialog.get_settings()
            for key, value in settings.items():
                self.config.set(key, value)
            self.config.save_config()
            
            self.status_bar.showMessage("Settings saved", 3000)
    
    def show_about(self):
        """Show about dialog"""
        about_text = """
        <h2>Advanced Metadata Remover</h2>
        <p>Version 1.0.0</p>
        <p>Remove metadata from images, documents, videos, and audio files.</p>
        <p><b>Supported Formats:</b></p>
        <ul>
            <li>Images: JPEG, PNG, TIFF, WebP, etc.</li>
            <li>Documents: PDF, DOCX, XLSX, PPTX</li>
            <li>Audio: MP3, FLAC, M4A, WAV</li>
            <li>Video: MP4, AVI, MOV, MKV</li>
        </ul>
        <p>© 2025 - Built with Python & PySide6</p>
        """
        
        QMessageBox.about(self, "About", about_text)
    
    def closeEvent(self, event):
        """Handle window close event"""
        # Save window size
        self.config.set('window_width', self.width())
        self.config.set('window_height', self.height())
        self.config.save_config()
        
        event.accept()
