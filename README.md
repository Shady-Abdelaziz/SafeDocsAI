# SafeDocsAI 🤖📄

> **AI-Powered Question Answering Service** with Semantic Search, Document Processing, and Multi-User Support

[![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![Qdrant](https://img.shields.io/badge/Qdrant-Vector_DB-FF6B6B?logo=qdrant)](https://qdrant.tech/)
[![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-4FC3F7?logo=ollama)](https://ollama.ai/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker)](https://docker.com/)

## 🎯 Project Overview

SafeDocsAI is a sophisticated AI-powered question-answering service that allows users to upload documents (PDF/TXT) and ask intelligent questions about their content. The system leverages cutting-edge technologies including **semantic chunking**, **vector embeddings**, and **local LLM inference** to provide accurate, context-aware responses.

**🔗 GitHub Repository:** [https://github.com/Shady-Abdelaziz/SafeDocsAI](https://github.com/Shady-Abdelaziz/SafeDocsAI)

---

## 🏗️ System Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        UI[Web UI - HTML/JS]
        API_CLIENT[API Clients]
    end
    
    subgraph "API Gateway"
        FASTAPI[FastAPI Application]
        AUTH[JWT Authentication]
        CORS[CORS Middleware]
    end
    
    subgraph "Core Services"
        DOC_PROC[Document Processor]
        AI_CORE[AI Core Engine]
        SEMANTIC[Semantic Chunker]
    end
    
    subgraph "Data Layer"
        SQLITE[(SQLite DB)]
        QDRANT[(Qdrant Vector DB)]
        OLLAMA[Ollama LLM Service]
    end
    
    subgraph "Document Processing Pipeline"
        UPLOAD[File Upload] --> DOCLING[Docling Parser]
        DOCLING --> SEMANTIC
        SEMANTIC --> EMBED[Nomic Embeddings]
        EMBED --> QDRANT
    end
    
    subgraph "Question Answering Pipeline"
        QUESTION[User Question] --> RETRIEVER[Vector Similarity Search]
        RETRIEVER --> QDRANT
        QDRANT --> CONTEXT[Retrieved Context]
        CONTEXT --> LLM_CHAIN[Conversational Chain]
        LLM_CHAIN --> OLLAMA
        OLLAMA --> RESPONSE[Generated Answer]
    end
    
    UI --> FASTAPI
    API_CLIENT --> FASTAPI
    FASTAPI --> AUTH
    FASTAPI --> DOC_PROC
    FASTAPI --> AI_CORE
    DOC_PROC --> SEMANTIC
    AI_CORE --> QDRANT
    AI_CORE --> OLLAMA
    FASTAPI --> SQLITE
```

---

## 🚀 Key Features

### **🔐 Multi-User Authentication**
- JWT-based secure authentication with HTTP-only cookies
- User registration and login system
- Isolated document spaces per user
- Protected API endpoints

### **📄 Advanced Document Processing**
- **Docling Integration**: Superior PDF parsing with markdown conversion
- **Semantic Chunking**: Context-aware text splitting using LangChain
- **Multi-format Support**: PDF and TXT files with robust encoding detection
- **File Validation**: Size limits and content verification

### **🧠 Intelligent Vector Search**
- **Qdrant Vector Database**: High-performance semantic similarity search
- **Nomic Embeddings**: 768-dimensional semantic vectors
- **Smart Retrieval**: Configurable similarity thresholds and top-k results
- **User Isolation**: Separate vector collections per user

### **🤖 Conversational AI**
- **Local LLM**: Privacy-focused inference using Ollama (Llama 3.1)
- **Contextual Memory**: Per-user conversation history
- **Streaming Responses**: Real-time answer generation
- **Custom Prompting**: Optimized prompts for document-based Q&A

### **📊 Analytics & Monitoring**
- Query logging with response times and metadata
- User statistics (document count, query history)
- Document management with chunk information
- Performance metrics tracking

---

## 🛠️ Tech Stack

| Category | Technology | Purpose |
|----------|------------|---------|
| **Backend Framework** | FastAPI 0.104.1 | High-performance async API |
| **Authentication** | JWT + SQLite | Secure sessions & user data |
| **Vector Database** | Qdrant 1.15.0 | Semantic search & embeddings |
| **Language Model** | Ollama (Llama 3.1:8b) | Local LLM inference |
| **Embeddings** | Nomic-embed-text | 768-dim semantic vectors |
| **Document Parser** | Docling 2.43.0 | Advanced PDF processing |
| **Text Processing** | LangChain 0.3.27 | Chunking & retrieval chains |
| **Orchestration** | Docker Compose | Containerized deployment |
| **Frontend** | HTML/CSS/JavaScript | Responsive web interface |

---

## 🔧 Quick Start

### **# AI Q&A Service - Docker Deployment

## 🚀 Prerequisites
- Docker & Docker Compose
- 10GB+ free disk space
- Good internet connection (if downloading models)

---

## 📦 Deployment Instructions

### Step 1: Clone and Start Services
```bash
git clone <your-repo-url>
cd ai-qa-service
docker-compose up -d
```

### Step 2: Setup AI Models 

**Download models directly in the container:**

Open your terminal/command prompt and run these commands:

```bash
# Enter the Ollama container
docker exec -it ollama-service bash
```

Now you'll be **inside the container**. Run these commands one by one:

```bash
# Pull embedding model (takes 2-5 minutes)
ollama pull nomic-embed-text:latest

# Pull language model (takes 10-25 minutes) 
ollama pull llama3.1:8b

# Verify both models are installed
ollama list

# Exit back to your host terminal
exit
```

You'll see download progress bars for each model.

**Then restart your app:**
```bash
docker-compose restart app
```

---

## ✅ Verify Installation

1. **Check all services are running:**
   ```bash
   docker-compose ps
   ```

2. **Test the application:**
   - Visit: http://localhost:8000
   - Register account
   - Upload a document
   - Ask a question

3. **Check models in container:**
   ```bash
   docker exec -it ollama-service ollama list
   ```

---

## 🌐 Access Points

- **Web App**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Qdrant Dashboard**: http://localhost:6333/dashboard

---

## 🔧 Management Commands

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f app

# Restart if needed
docker-compose restart

# Clean everything (DELETES ALL DATA!)
docker-compose down -v
```

---

## 🆘 Troubleshooting

### App shows "model not found" error:
```bash
# Check if models exist in container
docker exec -it ollama-service ollama list

# If empty, follow Case 1 or Case 2 above
```

### Services won't start:
```bash
# Check status
docker-compose ps

# Check logs
docker-compose logs app
docker-compose logs ollama
```

### Out of disk space:
```bash
# Check Docker space usage
docker system df

# Clean unused containers/images
docker system prune
```

---

## 📊 What Gets Downloaded/Copied

| Model | Size | Purpose |
|-------|------|---------|
| nomic-embed-text:latest | ~500MB | Document embeddings |
| llama3.1:8b | ~4.7GB | AI responses |
| **Total** | **~5.2GB** | **Required models** |

---

## 🎯 Quick Test Steps

1. Visit http://localhost:8000
2. Register new account  
3. Upload a PDF/TXT file
4. Ask: "What is this document about?"
5. Should get relevant response in 5-15 seconds

**If you get "no models found" - follow Case 1 or Case 2 setup above!**
---

## 📡 API Reference

### **Authentication Endpoints**
```http
POST /api/auth/register    # User registration
POST /api/auth/login       # User login
POST /api/auth/logout      # User logout
GET  /api/auth/me          # Get current user
```

### **Document Operations**
```http
POST /api/upload           # Upload document
GET  /api/documents        # List user documents
GET  /api/stats            # User statistics
```

### **Question Answering**
```http
POST /api/ask              # Ask question (JSON response)
GET  /api/ask-stream       # Ask question (streaming response)
GET  /api/query-history    # Query history
```



---

## 🎨 Web Interface

The application includes a modern, responsive web interface:

- **🔑 Login/Register**: User authentication pages
- **📊 Dashboard**: Document upload, chat interface, statistics
- **📱 Mobile Responsive**: Works on all device sizes
- **⚡ Real-time Chat**: Streaming responses with typing indicators
- **📈 Analytics**: Query history and document management

---

## 🔍 Technical Deep Dive

### **Semantic Chunking Pipeline**

```python
# Document Processing Flow
Document → Docling Parser → Raw Text → Semantic Chunker → Embeddings → Qdrant
```

1. **Document Parsing**: Docling converts PDFs to clean markdown
2. **Semantic Chunking**: LangChain's SemanticChunker groups related content
3. **Embedding Generation**: Nomic-embed-text creates 768-dim vectors
4. **Vector Storage**: Qdrant stores embeddings with metadata

### **Retrieval Optimization**

```python
# Enhanced retrieval parameters
retriever = vectorstore.as_retriever(
    search_type="similarity_score_threshold",
    search_kwargs={
        "k": 10,                    # Top 10 chunks
        "score_threshold": 0.3,     # Similarity threshold
    }
)
```

### **User Isolation Strategy**

Each user gets a dedicated Qdrant collection:
- Collection naming: `documents_user_{user_id}`
- Isolated embeddings and metadata
- Automatic collection management
- Clean separation of user data

---

## 🐳 Docker Architecture

```yaml
services:
  qdrant:      # Vector database
  ollama:      # LLM service with model auto-pull
  app:         # FastAPI application
```

**Features:**
- Health checks for all services
- Automatic model downloading
- Persistent data volumes
- Network isolation
- Restart policies

---

## 🚀 Deployment Options

### **Local Development**
```bash
docker-compose up -d
```

### **Production Deployment**
- **Cloud Platforms**: AWS, GCP, Azure
- **Container Orchestration**: Kubernetes, Docker Swarm
- **Reverse Proxy**: Nginx, Traefik
- **SSL/TLS**: Let's Encrypt, CloudFlare

### **Environment Configuration**
```env
QDRANT_HOST=localhost
QDRANT_PORT=6333
OLLAMA_HOST=http://localhost:11434
JWT_SECRET_KEY=your-secret-key
EMBEDDING_MODEL=nomic-embed-text:latest
LLM_MODEL=llama3.1:8b
```

---

## 📊 Performance & Scaling

### **Current Capabilities**
- **Concurrent Users**: 50+ simultaneous users
- **Document Size**: Up to 10MB per file
- **Response Time**: 2-5 seconds average
- **Memory Usage**: ~4GB for LLM + 2GB for embeddings

### **Scaling Strategies**
- **Horizontal**: Multiple app instances behind load balancer
- **Vertical**: GPU acceleration for faster inference
- **Caching**: Redis for frequent queries
- **CDN**: Static asset optimization

---

## 🔒 Security Features

- **JWT Authentication**: Secure token-based auth
- **HTTP-Only Cookies**: XSS protection
- **Input Validation**: File type and size restrictions
- **SQL Injection Protection**: Parameterized queries
- **CORS Configuration**: Cross-origin request handling
- **Local Processing**: No data sent to external APIs

---

## 🛣️ Roadmap

### **📄 Document Processing Enhancements**
- [ ] **OCR Integration**: Tesseract/PaddleOCR for scanned PDFs and images
- [ ] **Extended Format Support**: DOCX, PPTX, XLSX, CSV, JSON, XML, HTML
- [ ] **Multi-Document Chat**: Cross-document questioning and analysis
- [ ] **Batch Processing**: Upload and process multiple files simultaneously
- [ ] **Document Versioning**: Track changes and maintain document history
- [ ] **Smart Content Extraction**: Tables, images, charts recognition

### **🌍 Multilingual & Accessibility**
- [ ] **Full Multilingual Support**: Arabic, Spanish, French, German, Chinese, Japanese
- [ ] **Language Auto-Detection**: Automatic document language identification
- [ ] **Cross-Language Search**: Query in one language, search in another
- [ ] **RTL Language Support**: Better Arabic and Hebrew text handling
- [ ] **Voice Integration**: 
  - Speech-to-Text for voice questions
  - Text-to-Speech for answer playback
  - Voice commands for navigation


### **🔄 Multi-Document Intelligence**
- [ ] **Cross-Document Analysis**: Compare and correlate information across files
- [ ] **Document Relationships**: Automatic linking of related content
- [ ] **Conversation Context**: Maintain context across multiple document discussions
- [ ] **Smart Summarization**: Multi-document summaries and insights
- [ ] **Document Collections**: Group related documents for batch queries

### **🎤 Voice & Audio Features**
- [ ] **Voice Commands**: 
  - "Upload document", "Search for...", "Summarize this"
  - Navigation and control via voice
- [ ] **Multiple TTS Engines**: OpenAI TTS, Google TTS, Azure Speech
- [ ] **Voice Profiles**: Personalized voice preferences per user
- [ ] **Audio Document Support**: Transcribe audio files (MP3, WAV, M4A)
- [ ] **Real-time Voice Chat**: Live voice conversations with AI


---

## 📄 License

This project is licensed under the Apache License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **Qdrant** - High-performance vector database
- **Ollama** - Local LLM inference platform
- **LangChain** - LLM application framework
- **Docling** - Advanced document processing
- **FastAPI** - Modern Python web framework

---

**⭐ Star this repository if you find it useful!**
