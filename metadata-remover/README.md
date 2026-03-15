# Advanced Metadata Remover

A professional desktop application for removing metadata from various file types including images, documents, videos, and audio files. Works completely offline with a modern, user-friendly interface.

## Features

- 🖼️ **Multiple Format Support**
  - Images: JPEG, PNG, TIFF, WebP, BMP, HEIC
  - Documents: PDF, DOCX, XLSX, PPTX
  - Audio: MP3, FLAC, M4A, OGG, WAV
  - Video: MP4, AVI, MOV, MKV, WebM

- 🎨 **Modern Interface**
  - Beautiful dark-themed UI
  - Drag-and-drop support
  - Batch processing
  - Real-time metadata preview
  - Progress tracking

- 🔒 **Privacy Features**
  - Completely offline - no internet required
  - Automatic file backups
  - Detailed removal reports
  - Verification of metadata removal

- ⚙️ **Customizable Settings**
  - Configure backup locations
  - Choose output directories
  - Select report formats (HTML/JSON)
  - Auto-verification options

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Setup

1. Clone or download this repository
2. Navigate to the project directory:
   ```bash
   cd metadata-remover
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Running the Application

```bash
python src/main.py
```

Or from the project root:

```bash
python -m src.main
```

### Basic Workflow

1. **Add Files**
   - Drag and drop files onto the application window
   - Or use "File > Add Files" from the menu
   - Or click the drop zone to browse for files

2. **Preview Metadata**
   - Click on any file in the list to view its metadata
   - See what information will be removed

3. **Configure Settings** (Optional)
   - Click "Settings" to configure options
   - Enable/disable backups
   - Set output directory
   - Configure report generation

4. **Remove Metadata**
   - Click "Remove Metadata" button
   - Confirm the action
   - Wait for processing to complete
   - View the generated report

### Keyboard Shortcuts

- `Ctrl+O` - Add files
- `Ctrl+,` - Open settings
- `Ctrl+Q` - Exit application

## Building Standalone Executable

To create a standalone executable that doesn't require Python:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name="MetadataRemover" src/main.py
```

The executable will be in the `dist` folder.

## Project Structure

```
metadata-remover/
├── src/
│   ├── main.py              # Application entry point
│   ├── ui/
│   │   ├── main_window.py   # Main application window
│   │   ├── widgets.py       # Custom UI widgets
│   │   └── styles.py        # UI styling
│   ├── core/
│   │   ├── metadata_remover.py  # Metadata removal engine
│   │   ├── file_handler.py      # File operations
│   │   └── reporter.py          # Report generation
│   └── utils/
│       └── config.py        # Configuration management
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Supported Metadata Types

The application removes various types of metadata including:

- **Images**: EXIF data, GPS coordinates, camera information, timestamps, software info
- **Documents**: Author, title, subject, keywords, creation/modification dates, revision history
- **Audio/Video**: Artist, album, track info, encoding software, duration, codecs

## How It Works

1. **Detection**: Automatically detects file type and appropriate removal method
2. **Backup**: Creates a backup copy (if enabled) before modification
3. **Removal**: Uses specialized libraries for each file type to remove metadata
4. **Verification**: Optionally verifies that metadata was successfully removed
5. **Reporting**: Generates detailed reports of the operation

## Privacy & Security

- All processing is done **locally** on your computer
- No internet connection required
- No data is sent to external servers
- Original files can be backed up automatically
- Source code is available for audit

## Troubleshooting

### "Module not found" errors
Make sure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Files not processing
- Check that the file format is supported
- Ensure files are not locked by another application
- Try running the application as administrator

### Application won't start
- Verify Python version (3.8+)
- Check that PySide6 is properly installed
- Try reinstalling dependencies

## License

This project is provided as-is for personal use.

## Credits

Built with:
- Python 3
- PySide6 (Qt for Python)
- Pillow (Image processing)
- pikepdf (PDF metadata)
- python-docx (Word documents)
- openpyxl (Excel spreadsheets)
- python-pptx (PowerPoint presentations)
- mutagen (Audio/Video metadata)

## Contributing

Feel free to submit issues, feature requests, or improvements!

## Changelog

### Version 1.0.0
- Initial release
- Support for images, documents, audio, and video
- Modern dark-themed UI
- Batch processing
- Metadata preview
- Automatic backups
- Report generation
