@echo off
REM Document Intelligence System - Server Start Script for Windows

echo ==========================================
echo Starting Document Intelligence Server
echo ==========================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo X Virtual environment not found!
    echo Please run setup_windows.bat first
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo √ Virtual environment activated
echo.

REM Check if .env file exists
if not exist ".env" (
    echo X .env file not found!
    echo Please create .env file with your configuration
    pause
    exit /b 1
)

REM Check if PostgreSQL is running
echo Checking PostgreSQL connection...
python -c "import os; from dotenv import load_dotenv; from sqlalchemy import create_engine; load_dotenv(); engine = create_engine(os.getenv('DATABASE_URL')); connection = engine.connect(); connection.close(); print('√ Database connection successful')" 2>nul
if errorlevel 1 (
    echo X Database connection failed
    echo Please ensure PostgreSQL is running and DATABASE_URL is correct
    pause
    exit /b 1
)
echo.

REM Start the server
echo Starting Flask server...
echo Server will be available at: http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo ==========================================
echo.

python run.py
