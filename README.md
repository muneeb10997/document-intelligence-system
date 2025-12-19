# AI-Powered Document Intelligence System

A production-ready multi-agent document intelligence backend that processes PDFs and images, extracts text using OCR, and answers questions using AI-powered retrieval-augmented generation (RAG).

## 🚀 Features

- **Multi-Agent Architecture**: 3 specialized agents (Ingestion, Indexing, QA) orchestrated via Agent Manager
- **Document Processing**: Supports PDF and image files (JPG, PNG, etc.)
- **OCR Capability**: Extracts text from images using Tesseract
- **Vector Search**: FAISS-based semantic search for relevant content retrieval
- **AI-Powered Q&A**: Google Gemini API for intelligent question answering
- **REST API**: Complete API for document upload, management, and querying
- **PostgreSQL Database**: Persistent storage for document metadata
- **Source Citations**: Every answer includes source references with page numbers and confidence scores

---

## 📋 Table of Contents

- [System Requirements](#system-requirements)
- [Quick Start](#quick-start)
- [Platform-Specific Setup](#platform-specific-setup)
  - [Linux Setup](#linux-setup)
  - [Mac Setup](#mac-setup)
  - [Windows Setup](#windows-setup)
- [Configuration](#configuration)
- [API Documentation](#api-documentation)
- [Testing with Postman](#testing-with-postman)
- [Sample Questions](#sample-questions)
- [Troubleshooting](#troubleshooting)
- [System Architecture](#system-architecture)

---

## 🖥️ System Requirements

- **Python**: 3.9 or higher
- **PostgreSQL**: 12 or higher
- **Tesseract OCR**: For image text extraction
- **Google Gemini API Key**: For AI processing

---

## ⚡ Quick Start

### 1. Clone the Repository
```bash
git clone <repository-url>
cd document-intelligence-system
```

### 2. Run Setup Script (Choose Your Platform)

**Linux/Mac:**
```bash
chmod +x setup_linux_mac.sh
./setup_linux_mac.sh
```


**Windows:**
```cmd
setup_windows.bat
```

### 3. Configure Environment
Edit `.env` file with your credentials:
```env
GEMINI_API_KEY=your_gemini_api_key_here
DATABASE_URL=postgresql://user:password@localhost:5432/doc_intelligence
```

### 4. Start the Server

**Linux/Mac:**
```bash
./start_server.sh
```

**Windows:**
```cmd
start_server.bat
```

Server will start at: `http://localhost:5000`

---

## 🔧 Platform-Specific Setup

### Linux Setup

**Prerequisites:**
```bash
# Update system
sudo apt update

# Install Python 3.9+
sudo apt install python3 python3-pip python3-venv

# Install PostgreSQL
sudo apt install postgresql postgresql-contrib

# Install Tesseract OCR
sudo apt install tesseract-ocr

# Install Poppler (for PDF processing)
sudo apt install poppler-utils
```

**Setup Database:**
```bash
# Start PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Create database
sudo -u postgres psql
CREATE DATABASE doc_intelligence;
CREATE USER your_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE doc_intelligence TO your_user;
\q
```

**Run Setup Script:**
```bash
chmod +x setup_linux_mac.sh
./setup_linux_mac.sh
```

---

### Mac Setup

**Prerequisites:**
```bash
# Install Homebrew (if not installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python
brew install python@3.9

# Install PostgreSQL
brew install postgresql@14
brew services start postgresql@14

# Install Tesseract OCR
brew install tesseract

# Install Poppler
brew install poppler
```

**Setup Database:**
```bash
# Create database
psql postgres
CREATE DATABASE doc_intelligence;
CREATE USER your_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE doc_intelligence TO your_user;
\q
```

**Run Setup Script:**
```bash
chmod +x setup_linux_mac.sh
./setup_linux_mac.sh
```

---

### Windows Setup

**Prerequisites:**

1. **Install Python 3.9+**
   - Download from: https://www.python.org/downloads/
   - Check "Add Python to PATH" during installation

2. **Install PostgreSQL**
   - Download from: https://www.postgresql.org/download/windows/
   - Remember your password during installation
   - Default port: 5432

3. **Install Tesseract OCR**
   - Download from: https://github.com/UB-Mannheim/tesseract/wiki
   - Add to PATH: `C:\Program Files\Tesseract-OCR`

4. **Install Poppler**
   - Download from: https://github.com/oschwartz10612/poppler-windows/releases/
   - Extract and add `bin` folder to PATH

**Setup Database:**
```cmd
# Open psql (from Start Menu)
CREATE DATABASE doc_intelligence;
CREATE USER your_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE doc_intelligence TO your_user;
\q
```

**Run Setup Script:**
```cmd
setup_windows.bat
```

---

## ⚙️ Configuration

### Environment Variables (.env)

```env
# Google Gemini API Configuration
GEMINI_API_KEY=your_api_key_here
GEMINI_CHAT_MODEL=gemini-2.0-flash-exp
GEMINI_EMBEDDING_MODEL=models/text-embedding-004

# Database Configuration
DATABASE_URL=postgresql://user:password@localhost:5432/doc_intelligence

# Server Configuration
FLASK_ENV=development
FLASK_DEBUG=True
PORT=5000

# Storage Configuration
UPLOAD_FOLDER=storage/uploads
VECTOR_STORE_PATH=storage/vectors

# Processing Configuration
MAX_FILE_SIZE=10485760
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
```

### Get Google Gemini API Key

1. Go to: https://aistudio.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key and paste it in `.env` file

---

## 📡 API Documentation

Base URL: `http://localhost:5000/api`

### 1. Health Check

**Endpoint:** `GET /api/health`

**Description:** Check system status and agent availability

**cURL Example:**
```bash
curl -X GET http://localhost:5000/api/health
```

**Response:**
```json
{
  "status": "healthy",
  "message": "System is operational",
  "agents": {
    "status": "active",
    "ingestion_agent": {
      "agent_name": "IngestionAgent",
      "agent_type": "IngestionAgent",
      "status": "active"
    },
    "indexing_agent": {
      "agent_name": "IndexingAgent",
      "agent_type": "IndexingAgent",
      "status": "active"
    },
    "qa_agent": {
      "agent_name": "QAAgent",
      "agent_type": "QAAgent",
      "status": "active"
    }
  }
}
```

---

### 2. Upload Document

**Endpoint:** `POST /api/documents/upload`

**Description:** Upload PDF or image file for processing

**cURL Example:**
```bash
curl -X POST http://localhost:5000/api/documents/upload \
  -F "file=@/path/to/your/document.pdf"
```

**Postman Setup:**
- Method: POST
- URL: `http://localhost:5000/api/documents/upload`
- Body: form-data
- Key: `file` (type: File)
- Value: Select your PDF or image file

**Response:**
```json
{
  "document_id": "8abb2f9e-c83c-4777-a381-7285c8f84f82",
  "filename": "document.pdf",
  "status": "COMPLETED",
  "page_count": 3,
  "word_count": 367,
  "chunks_count": 5
}
```

**Status Codes:**
- 200: Success
- 400: Invalid file or missing file
- 500: Processing error

---

### 3. List Documents

**Endpoint:** `GET /api/documents`

**Description:** Get list of all uploaded documents with pagination

**Query Parameters:**
- `page` (optional): Page number (default: 1)
- `per_page` (optional): Items per page (default: 10)

**cURL Example:**
```bash
curl -X GET "http://localhost:5000/api/documents?page=1&per_page=10"
```

**Response:**
```json
{
  "documents": [
    {
      "document_id": "8abb2f9e-c83c-4777-a381-7285c8f84f82",
      "filename": "document.pdf",
      "file_type": "pdf",
      "file_size": 525427,
      "status": "completed",
      "chunks_count": 5,
      "created_at": "2025-12-19T12:37:59.863690",
      "processed_at": "2025-12-19T12:38:01.914739",
      "updated_at": "2025-12-19T12:38:01.918357",
      "error_message": null
    }
  ],
  "total": 1,
  "page": 1,
  "per_page": 10,
  "pages": 1
}
```

---

### 4. Get Document Details

**Endpoint:** `GET /api/documents/{document_id}`

**Description:** Get detailed information about a specific document

**cURL Example:**
```bash
curl -X GET http://localhost:5000/api/documents/8abb2f9e-c83c-4777-a381-7285c8f84f82
```

**Response:**
```json
{
  "document_id": "8abb2f9e-c83c-4777-a381-7285c8f84f82",
  "filename": "document.pdf",
  "file_type": "pdf",
  "file_size": 525427,
  "status": "completed",
  "chunks_count": 5,
  "created_at": "2025-12-19T12:37:59.863690",
  "processed_at": "2025-12-19T12:38:01.914739",
  "updated_at": "2025-12-19T12:38:01.918357",
  "error_message": null
}
```

---

### 5. Ask Question

**Endpoint:** `POST /api/documents/{document_id}/ask`

**Description:** Ask questions about the uploaded document

**cURL Example:**
```bash
curl -X POST http://localhost:5000/api/documents/8abb2f9e-c83c-4777-a381-7285c8f84f82/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is this document about?"}'
```

**Postman Setup:**
- Method: POST
- URL: `http://localhost:5000/api/documents/{document_id}/ask`
- Headers: `Content-Type: application/json`
- Body (raw JSON):
```json
{
  "question": "What is this document about?"
}
```

**Response:**
```json
{
  "document_id": "8abb2f9e-c83c-4777-a381-7285c8f84f82",
  "document_filename": "document.pdf",
  "question": "What is this document about?",
  "answer": "This document is about...",
  "confidence": 0.85,
  "model": "gemini-2.0-flash-exp",
  "sources": [
    {
      "chunk_id": 18,
      "page_number": 1,
      "relevance_score": 0.85,
      "text": "Excerpt from the document..."
    }
  ]
}
```

**Confidence Score:** 0.0-1.0 (0-100% indicating answer reliability)

---

### 6. Delete Document

**Endpoint:** `DELETE /api/documents/{document_id}`

**Description:** Delete a document and its associated data

**cURL Example:**
```bash
curl -X DELETE http://localhost:5000/api/documents/8abb2f9e-c83c-4777-a381-7285c8f84f82
```

**Response:**
```json
{
  "message": "Document deleted successfully",
  "document_id": "8abb2f9e-c83c-4777-a381-7285c8f84f82"
}
```

---

## 🧪 Testing with Postman

### Complete Testing Workflow

#### Step 1: Check System Health

1. Open Postman
2. Create new request:
   - Method: **GET**
   - URL: `http://localhost:5000/api/health`
3. Click **Send**
4. ✅ Verify all 3 agents show "active" status

---

#### Step 2: Upload a Document

1. Create new request:
   - Method: **POST**
   - URL: `http://localhost:5000/api/documents/upload`
2. Go to **Body** tab
3. Select **form-data**
4. Add key: `file`
5. Change dropdown from "Text" to **"File"**
6. Click **Select Files** and choose your PDF or image
7. Click **Send**
8. ✅ **Copy the `document_id` from response!**

---

#### Step 3: Ask Questions

1. Create new request:
   - Method: **POST**
   - URL: `http://localhost:5000/api/documents/{document_id}/ask`
   - Replace `{document_id}` with the ID from Step 2
2. Go to **Headers** tab
   - Add: `Content-Type` = `application/json`
3. Go to **Body** tab
4. Select **raw** and **JSON**
5. Enter:
```json
{
  "question": "What is this document about?"
}
```
6. Click **Send**
7. ✅ Review the answer, confidence score, and sources

---

#### Step 4: List All Documents

1. Create new request:
   - Method: **GET**
   - URL: `http://localhost:5000/api/documents`
2. Click **Send**
3. ✅ View all uploaded documents

---

#### Step 5: Get Document Details

1. Create new request:
   - Method: **GET**
   - URL: `http://localhost:5000/api/documents/{document_id}`
2. Click **Send**
3. ✅ View detailed document information

---

#### Step 6: Delete Document (Optional)

1. Create new request:
   - Method: **DELETE**
   - URL: `http://localhost:5000/api/documents/{document_id}`
2. Click **Send**
3. ✅ Confirm deletion

---

### Postman Collection Setup

**Create Environment Variables:**
1. Click "Environments" → "Create Environment"
2. Name it: "Local Development"
3. Add variables:
   - `base_url` = `http://localhost:5000`
   - `document_id` = (leave empty, will be set after upload)

**Use Variables in Requests:**
- URL: `{{base_url}}/api/health`
- URL: `{{base_url}}/api/documents/{{document_id}}/ask`

---

## 💡 Sample Questions

### For Technical Documents
```json
{"question": "What is the main objective?"}
{"question": "What are the requirements?"}
{"question": "What technology stack is mentioned?"}
{"question": "Summarize the key points"}
{"question": "What are the deliverables?"}
{"question": "What is the timeline?"}
{"question": "What are the evaluation criteria?"}
```

### For General Documents
```json
{"question": "What is this document about?"}
{"question": "Who is the author?"}
{"question": "What are the main topics covered?"}
{"question": "Summarize the content"}
{"question": "What dates are mentioned?"}
{"question": "What is the purpose of this document?"}
```

### For Invoices/Receipts
```json
{"question": "What is the total amount?"}
{"question": "What is the invoice number?"}
{"question": "When was this issued?"}
{"question": "Who is the vendor?"}
{"question": "What items are listed?"}
{"question": "What is the payment due date?"}
```

### For Contracts
```json
{"question": "What are the terms?"}
{"question": "What is the duration?"}
{"question": "Who are the parties involved?"}
{"question": "What are the payment terms?"}
{"question": "What are the termination clauses?"}
```

### For Images with Text
```json
{"question": "What text is visible in this image?"}
{"question": "Describe the content"}
{"question": "What information is shown?"}
{"question": "Extract all text from this image"}
{"question": "What is written on this image?"}
```

---

## 🔍 Understanding Confidence Scores

**Confidence Score Range:** 0.0-1.0 (0-100%)

- **0.8-1.0 (80-100%)**: Very high confidence - Answer is highly reliable
- **0.6-0.79 (60-79%)**: Good confidence - Answer is reliable
- **0.4-0.59 (40-59%)**: Moderate confidence - Answer may need verification
- **0.2-0.39 (20-39%)**: Low confidence - Answer might be uncertain
- **0.0-0.19 (0-19%)**: Very low confidence - Question may be unclear or information not in document

**Factors Affecting Confidence:**
- Relevance of retrieved context to the question
- Quality of OCR text extraction (for images)
- Clarity and specificity of the question
- Amount of relevant information in the document

---

## 🐛 Troubleshooting

### Server Won't Start

**Problem:** `Connection refused` or server not starting

**Solutions:**
1. Check if port 5000 is already in use:
   ```bash
   # Linux/Mac
   lsof -i :5000
   
   # Windows
   netstat -ano | findstr :5000
   ```
2. Kill the process or change port in `.env`
3. Verify PostgreSQL is running:
   ```bash
   # Linux
   sudo systemctl status postgresql
   
   # Mac
   brew services list
   
   # Windows
   # Check Services app for PostgreSQL
   ```

---

### Database Connection Error

**Problem:** `Could not connect to database`

**Solutions:**
1. Verify PostgreSQL is running
2. Check DATABASE_URL in `.env` file
3. Test connection:
   ```bash
   psql -h localhost -U your_user -d doc_intelligence
   ```
4. Ensure database exists:
   ```sql
   CREATE DATABASE doc_intelligence;
   ```

---

### OCR Not Working

**Problem:** Images upload but no text extracted

**Solutions:**
1. Verify Tesseract is installed:
   ```bash
   tesseract --version
   ```
2. Check Tesseract is in PATH
3. Reinstall Tesseract if needed

---

### PDF Processing Error

**Problem:** PDFs fail to upload or process

**Solutions:**
1. Verify Poppler is installed:
   ```bash
   # Linux/Mac
   pdftoppm -v
   
   # Windows
   # Check if poppler bin folder is in PATH
   ```
2. Check PDF file is not corrupted
3. Ensure file size is under limit (10MB default)

---

### Low Confidence Scores

**Problem:** All answers have low confidence

**Solutions:**
1. Make questions more specific
2. Ensure document was processed correctly (check chunks_count > 0)
3. Verify document contains relevant information
4. Try rephrasing the question

---

### API Key Error

**Problem:** `Invalid API key` or authentication errors

**Solutions:**
1. Verify GEMINI_API_KEY in `.env` file
2. Get new API key from: https://aistudio.google.com/app/apikey
3. Ensure no extra spaces in API key
4. Restart server after updating `.env`

---

## 📊 System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     REST API Layer                       │
│                    (Flask Routes)                        │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                   Agent Manager                          │
│              (Orchestration Layer)                       │
└─────┬──────────────┬──────────────┬─────────────────────┘
      │              │              │
      ▼              ▼              ▼
┌──────────┐  ┌──────────┐  ┌──────────┐
│Ingestion │  │ Indexing │  │    QA    │
│  Agent   │  │  Agent   │  │  Agent   │
└──────────┘  └──────────┘  └──────────┘
      │              │              │
      ▼              ▼              ▼
┌──────────┐  ┌──────────┐  ┌──────────┐
│   OCR    │  │  Vector  │  │  Gemini  │
│Tesseract │  │  FAISS   │  │   API    │
└──────────┘  └──────────┘  └──────────┘
      │              │              │
      └──────────────┴──────────────┘
                     │
                     ▼
            ┌────────────────┐
            │   PostgreSQL   │
            │    Database    │
            └────────────────┘
```

### Agent Responsibilities

**1. Ingestion Agent**
- Accepts uploaded files (PDF/images)
- Extracts text using OCR (Tesseract) for images
- Extracts text from PDFs using PyPDF2
- Stores raw text and metadata in database
- Handles file validation and error handling

**2. Indexing Agent**
- Chunks extracted text into manageable pieces
- Generates embeddings using Google Gemini API
- Stores embeddings in FAISS vector database
- Maintains mapping between chunks and source documents
- Optimizes for semantic search

**3. QA Agent**
- Receives user questions
- Generates question embeddings
- Performs semantic search in FAISS
- Retrieves relevant context chunks
- Generates answers using Google Gemini API
- Calculates confidence scores
- Provides source citations with page numbers

**Agent Manager (Orchestrator)**
- Coordinates workflow between agents
- Manages agent lifecycle
- Handles inter-agent communication
- Provides health monitoring
- Ensures proper error propagation

---

## 🛠️ Tech Stack

- **Backend Framework**: Flask (Python)
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Vector Database**: FAISS (Facebook AI Similarity Search)
- **AI/ML**: Google Gemini API
  - Chat Model: gemini-2.0-flash-exp
  - Embedding Model: text-embedding-004
- **OCR**: Tesseract
- **PDF Processing**: PyPDF2, pdf2image, Poppler
- **Image Processing**: Pillow (PIL)
- **Environment Management**: python-dotenv

---

## 📝 Project Structure

```
document-intelligence-system/
├── app/
│   ├── agents/                    # Multi-agent system
│   │   ├── __init__.py
│   │   ├── base_agent.py          # Base agent class
│   │   ├── ingestion_agent.py     # Document ingestion
│   │   ├── indexing_agent.py      # Vector indexing
│   │   └── qa_agent.py            # Question answering
│   ├── orchestrator/              # Agent coordination
│   │   ├── __init__.py
│   │   └── agent_manager.py       # Orchestration logic
│   ├── api/                       # API layer
│   │   ├── __init__.py
│   │   ├── routes.py              # API endpoints
│   │   └── schemas.py             # Request/response schemas
│   ├── services/                  # Business logic
│   │   ├── __init__.py
│   │   ├── document_service.py    # Document operations
│   │   └── vector_service.py      # Vector operations
│   ├── utils/                     # Utilities
│   │   ├── __init__.py
│   │   ├── exceptions.py          # Custom exceptions
│   │   └── logger.py              # Logging configuration
│   ├── __init__.py                # App factory
│   ├── config.py                  # Configuration
│   └── models.py                  # Database models
├── storage/
│   ├── uploads/                   # Uploaded files
│   └── vectors/                   # FAISS indices
├── .env                           # Environment variables
├── .env.example                   # Example configuration
├── requirements.txt               # Python dependencies
├── run.py                         # Application entry point
├── setup_linux_mac.sh             # Linux/Mac setup script
├── setup_windows.bat              # Windows setup script
├── start_server.sh                # Linux/Mac server start
├── start_server.bat               # Windows server start
├── README.md                      # This file
└── TECHNICAL_GUIDE.md             # Technical documentation
```

---

## 🚀 Next Steps

1. ✅ Complete setup using platform-specific script
2. ✅ Configure `.env` with your API keys and database credentials
3. ✅ Start the server using start script
4. ✅ Test with Postman using the examples above
5. ✅ Upload your first document
6. ✅ Ask questions and verify responses
7. ✅ Review TECHNICAL_GUIDE.md for implementation details

---

## 📚 Additional Resources

- **TECHNICAL_GUIDE.md**: Detailed technical implementation, architecture decisions, and evaluation criteria coverage
- **Google Gemini API**: https://ai.google.dev/
- **FAISS Documentation**: https://github.com/facebookresearch/faiss
- **Tesseract OCR**: https://github.com/tesseract-ocr/tesseract

---

## 📄 License

This project is for educational and demonstration purposes.

---

## 🤝 Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review TECHNICAL_GUIDE.md for implementation details
3. Verify all prerequisites are installed correctly
4. Check server logs for detailed error messages
5. Ensure all environment variables are properly configured

---

**Built with ❤️ using Flask, Google Gemini, and FAISS**
