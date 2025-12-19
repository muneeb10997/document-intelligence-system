#!/bin/bash

# Document Intelligence System - Server Start Script for Linux/Mac

echo "=========================================="
echo "Starting Document Intelligence Server"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run setup_linux_mac.sh first"
    exit 1
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found!"
    echo "Please create .env file with your configuration"
    exit 1
fi

# Check if PostgreSQL is running
echo "Checking PostgreSQL connection..."
python3 << EOF
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()
database_url = os.getenv('DATABASE_URL')

try:
    engine = create_engine(database_url)
    connection = engine.connect()
    connection.close()
    print("✅ Database connection successful")
except Exception as e:
    print(f"❌ Database connection failed: {e}")
    print("Please ensure PostgreSQL is running and DATABASE_URL is correct")
    exit(1)
EOF

if [ $? -ne 0 ]; then
    exit 1
fi
echo ""

# Start the server
echo "Starting Flask server..."
echo "Server will be available at: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo "=========================================="
echo ""

python run.py
