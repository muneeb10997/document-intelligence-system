#!/bin/bash

# Document Intelligence System - Setup Script for Linux/Mac
# This script sets up the complete environment for the project

echo "=========================================="
echo "Document Intelligence System Setup"
echo "=========================================="
echo ""

# Check if Python is installed
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.9 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "✅ Python $PYTHON_VERSION found"
echo ""

# Check if PostgreSQL is installed
echo "Checking PostgreSQL installation..."
if ! command -v psql &> /dev/null; then
    echo "⚠️  PostgreSQL is not installed."
    echo "Please install PostgreSQL 12 or higher:"
    echo "  - Linux: sudo apt install postgresql postgresql-contrib"
    echo "  - Mac: brew install postgresql@14"
    exit 1
fi
echo "✅ PostgreSQL found"
echo ""

# Check if Tesseract is installed
echo "Checking Tesseract OCR installation..."
if ! command -v tesseract &> /dev/null; then
    echo "⚠️  Tesseract OCR is not installed."
    echo "Please install Tesseract:"
    echo "  - Linux: sudo apt install tesseract-ocr"
    echo "  - Mac: brew install tesseract"
    exit 1
fi
echo "✅ Tesseract OCR found"
echo ""

# Check if Poppler is installed
echo "Checking Poppler installation..."
if ! command -v pdftoppm &> /dev/null; then
    echo "⚠️  Poppler is not installed."
    echo "Please install Poppler:"
    echo "  - Linux: sudo apt install poppler-utils"
    echo "  - Mac: brew install poppler"
    exit 1
fi
echo "✅ Poppler found"
echo ""

# Create virtual environment
echo "Creating Python virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists. Skipping..."
else
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
echo "✅ pip upgraded"
echo ""

# Install dependencies
echo "Installing Python dependencies..."
echo "This may take a few minutes..."
pip install -r requirements.txt > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "✅ All dependencies installed successfully"
else
    echo "❌ Failed to install dependencies. Please check requirements.txt"
    exit 1
fi
echo ""

# Create storage directories
echo "Creating storage directories..."
mkdir -p storage/uploads
mkdir -p storage/vectors
echo "✅ Storage directories created"
echo ""

# Check if .env file exists
echo "Checking environment configuration..."
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "✅ .env file created"
        echo ""
        echo "⚠️  IMPORTANT: Please edit .env file and add your:"
        echo "   - GEMINI_API_KEY"
        echo "   - DATABASE_URL"
        echo ""
    else
        echo "❌ .env.example not found. Please create .env manually."
        exit 1
    fi
else
    echo "✅ .env file exists"
fi
echo ""

# Initialize database
echo "Initializing database..."
python3 << EOF
from app import create_app
from app.models import Base
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

load_dotenv()

try:
    app = create_app()
    with app.app_context():
        from app.models import db
        db.create_all()
    print("✅ Database tables created successfully")
except Exception as e:
    print(f"⚠️  Database initialization failed: {e}")
    print("Please ensure PostgreSQL is running and DATABASE_URL is correct in .env")
EOF
echo ""

# Final instructions
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API keys and database credentials"
echo "2. Ensure PostgreSQL is running"
echo "3. Start the server with: ./start_server.sh"
echo "   Or manually: source venv/bin/activate && python run.py"
echo ""
echo "For testing, see README.md for Postman examples"
echo "For technical details, see TECHNICAL_GUIDE.md"
echo ""
echo "Happy coding! 🚀"
