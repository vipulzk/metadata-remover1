@echo off
echo Starting Advanced Metadata Remover...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH!
    echo.
    echo Please run install.bat first to set up the application.
    echo.
    pause
    exit /b 1
)

REM Run the application
python src\main.py

if %errorlevel% neq 0 (
    echo.
    echo Application encountered an error.
    echo.
    pause
)
