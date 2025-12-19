@echo off
REM Document Intelligence System - Setup Script for Windows
REM This script sets up the complete environment for the project

echo ==========================================
echo Document Intelligence System Setup
echo ==========================================
echo.

REM Check if Python is installed
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo X Python is not installed. Please install Python 3.9 or higher.
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo √ Python found
echo.

REM Check if PostgreSQL is installed
echo Checking PostgreSQL installation...
psql --version >nul 2>&1
if errorlevel 1 (
    echo ! PostgreSQL is not installed.
    echo Please install PostgreSQL 12 or higher from:
    echo https://www.postgresql.org/download/windows/
    pause
    exit /b 1
)
echo √ PostgreSQL found
echo.

REM Check if Tesseract is installed
echo Checking Tesseract OCR installation...
tesseract --version >nul 2>&1
if errorlevel 1 (
    echo ! Tesseract OCR is not installed.
    echo Please install Tesseract from:
    echo https://github.com/UB-Mannheim/tesseract/wiki
    echo And add it to your PATH
    pause
    exit /b 1
)
echo √ Tesseract OCR found
echo.

REM Check if Poppler is installed
echo Checking Poppler installation...
pdftoppm -v >nul 2>&1
if errorlevel 1 (
    echo ! Poppler is not installed.
    echo Please install Poppler from:
    echo https://github.com/oschwartz10612/poppler-windows/releases/
    echo And add the bin folder to your PATH
    pause
    exit /b 1
)
echo √ Poppler found
echo.

REM Create virtual environment
echo Creating Python virtual environment...
if exist "venv" (
    echo Virtual environment already exists. Skipping...
) else (
    python -m venv venv
    echo √ Virtual environment created
)
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo √ Virtual environment activated
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip >nul 2>&1
echo √ pip upgraded
echo.

REM Install dependencies
echo Installing Python dependencies...
echo This may take a few minutes...
pip install -r requirements.txt >nul 2>&1
if errorlevel 1 (
    echo X Failed to install dependencies. Please check requirements.txt
    pause
    exit /b 1
)
echo √ All dependencies installed successfully
echo.

REM Create storage directories
echo Creating storage directories...
if not exist "storage\uploads" mkdir storage\uploads
if not exist "storage\vectors" mkdir storage\vectors
echo √ Storage directories created
echo.

REM Check if .env file exists
echo Checking environment configuration...
if not exist ".env" (
    echo ! .env file not found. Creating from .env.example...
    if exist ".env.example" (
        copy .env.example .env >nul
        echo √ .env file created
        echo.
        echo ! IMPORTANT: Please edit .env file and add your:
        echo    - GEMINI_API_KEY
        echo    - DATABASE_URL
        echo.
    ) else (
        echo X .env.example not found. Please create .env manually.
        pause
        exit /b 1
    )
) else (
    echo √ .env file exists
)
echo.

REM Initialize database
echo Initializing database...
python -c "from app import create_app; from app.models import db; app = create_app(); app.app_context().push(); db.create_all(); print('√ Database tables created successfully')" 2>nul
if errorlevel 1 (
    echo ! Database initialization failed
    echo Please ensure PostgreSQL is running and DATABASE_URL is correct in .env
)
echo.

REM Final instructions
echo ==========================================
echo Setup Complete!
echo ==========================================
echo.
echo Next steps:
echo 1. Edit .env file with your API keys and database credentials
echo 2. Ensure PostgreSQL is running
echo 3. Start the server with: start_server.bat
echo    Or manually: venv\Scripts\activate.bat ^&^& python run.py
echo.
echo For testing, see README.md for Postman examples
echo For technical details, see TECHNICAL_GUIDE.md
echo.
echo Happy coding! 🚀
echo.
pause
