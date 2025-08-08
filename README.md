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

### **Prerequisites**
- Docker & Docker Compose
- 8GB+ RAM recommended
- 10GB+ disk space for models

### **Installation**

```bash
# Clone repository
git clone https://github.com/Shady-Abdelaziz/SafeDocsAI.git
cd SafeDocsAI

# Start all services
docker-compose up -d

# Monitor initial setup (downloads models ~5-10 mins)
docker-compose logs -f ollama

# Access the application
# Web UI: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### **Manual Setup (Alternative)**

```bash
# Install dependencies
pip install -r requirements.txt

# Install and start Ollama
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull nomic-embed-text:latest
ollama pull llama3.1:8b

# Start Qdrant
docker run -p 6333:6333 -v $(pwd)/qdrant_data:/qdrant/storage qdrant/qdrant

# Run application
uvicorn app:app --host 0.0.0.0 --port 8000
```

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

### **Example Usage**

```python
import requests

# Login
response = requests.post("http://localhost:8000/api/auth/login", 
                        json={"email": "user@example.com", "password": "password"})
token = response.json()["access_token"]

# Upload document
with open("document.pdf", "rb") as f:
    requests.post("http://localhost:8000/api/upload",
                 files={"file": f},
                 headers={"Authorization": f"Bearer {token}"})

# Ask question
response = requests.post("http://localhost:8000/api/ask",
                        json={"question": "What is this document about?"},
                        headers={"Authorization": f"Bearer {token}"})
print(response.json()["answer"])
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

### **Upcoming Features**
- [ ] Multiple document formats (DOCX, PPTX, etc.)
- [ ] Advanced search filters and sorting
- [ ] Document collaboration and sharing
- [ ] API rate limiting and quotas
- [ ] Multi-language support
- [ ] GraphQL API endpoint
- [ ] Kubernetes deployment manifests
- [ ] Redis caching layer

### **Performance Improvements**
- [ ] GPU acceleration for embeddings
- [ ] Async document processing
- [ ] Vector compression techniques
- [ ] Query result caching

---

## 🤝 Contributing

Contributions are welcome! Please see our [Contributing Guidelines](CONTRIBUTING.md).

### **Development Setup**
```bash
git clone https://github.com/Shady-Abdelaziz/SafeDocsAI.git
cd SafeDocsAI
pip install -r requirements.txt
pre-commit install
```

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **Qdrant** - High-performance vector database
- **Ollama** - Local LLM inference platform
- **LangChain** - LLM application framework
- **Docling** - Advanced document processing
- **FastAPI** - Modern Python web framework

---

**⭐ Star this repository if you find it useful!**
