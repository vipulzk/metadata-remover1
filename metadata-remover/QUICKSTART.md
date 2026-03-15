# Quick Start Guide

## Prerequisites Check

Before installing, make sure you have:

- ✅ **Windows 10/11** (or Windows 7/8 with updates)
- ✅ **Python 3.8+** installed

## Step 1: Install Python (if not installed)

1. Download Python from: **https://www.python.org/downloads/**
2. Run the installer
3. ⚠️ **IMPORTANT**: Check the box "Add Python to PATH" during installation
4. Click "Install Now"
5. Restart your computer after installation

### Verify Python Installation

Open Command Prompt and type:
```bash
python --version
```

You should see something like: `Python 3.11.x` or `Python 3.12.x`

## Step 2: Install the Application

1. Navigate to the `metadata-remover` folder
2. **Double-click `install.bat`**
3. Wait for all dependencies to install (may take 2-5 minutes)
4. You should see "Installation Complete!"

### Manual Installation (Alternative)

If the batch file doesn't work, open Command Prompt in the project folder and run:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Step 3: Run the Application

**Double-click `run.bat`** to start the application!

Or manually from Command Prompt:
```bash
python src\main.py
```

## Common Issues

### "Python is not recognized"
- Python is not installed or not in PATH
- Reinstall Python and check "Add Python to PATH"
- Restart your computer

### "No module named 'PySide6'"
- Dependencies not installed
- Run `install.bat` again
- Or manually: `python -m pip install PySide6`

### Application won't start
- Make sure you're in the correct folder
- Check that all files are present
- Try running from Command Prompt to see error messages

## Using the Application

1. **Add Files**: Drag and drop files or click the drop zone
2. **Preview**: Click any file to see its metadata
3. **Settings**: Configure backup and output options (⚙️ Settings button)
4. **Remove**: Click "Remove Metadata" button
5. **Report**: View the generated report after processing

## Need Help?

Check the full README.md for detailed documentation and troubleshooting.
