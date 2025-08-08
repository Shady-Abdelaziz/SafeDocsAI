from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, status, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import time
import json
import asyncio
from typing import Optional
import uvicorn
import os
import jwt
from datetime import datetime
# Import our modules
from auth import router as auth_router, SECRET_KEY, ALGORITHM
from main import AICore, init_db, init_qdrant, Question
from database import db_manager

# Initialize FastAPI app
app = FastAPI(
    title="AI-Powered Q&A Service",
    description="Upload documents and ask questions powered by AI",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include authentication routes
app.include_router(auth_router, prefix="/api/auth", tags=["Authentication"])

# Initialize AI Core
ai_core = None

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    global ai_core
    init_db()
    init_qdrant()
    ai_core = AICore()
    print("🚀 AI Q&A Service started successfully!")

# Fixed authentication function
async def get_current_user(request: Request) -> int:
    """Get current user from token in cookie or header"""
    token = None
    
    # Try to get token from cookie first
    if "access_token" in request.cookies:
        token = request.cookies["access_token"]
        if token.startswith("Bearer "):
            token = token[7:]  # Remove "Bearer " prefix
    
    # Try to get token from Authorization header
    if not token and "authorization" in request.headers:
        auth_header = request.headers["authorization"]
        if auth_header.startswith("Bearer "):
            token = auth_header[7:]
    
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No authentication token provided"
        )
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload.get("sub"))
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload"
            )
        return user_id
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )

# Serve HTML pages
@app.get("/", response_class=HTMLResponse)
async def serve_home():
    """Serve the login page"""
    with open("templates/login.html", "r", encoding="utf-8") as f:
        return HTMLResponse(f.read())

@app.get("/register", response_class=HTMLResponse) 
async def serve_register():
    """Serve the registration page"""
    with open("templates/register.html", "r", encoding="utf-8") as f:
        return HTMLResponse(f.read())

@app.get("/dashboard", response_class=HTMLResponse)
async def serve_dashboard():
    """Serve the dashboard page"""
    with open("templates/dashboard.html", "r", encoding="utf-8") as f:
        return HTMLResponse(f.read())

# API Endpoints
@app.post("/api/upload")
async def upload_document(
    file: UploadFile = File(...),
    user_id: int = Depends(get_current_user)
):
    """Upload and process a document"""
    allowed_types = {'.txt', '.pdf'}
    file_ext = os.path.splitext(file.filename)[1].lower()
    
    if file_ext not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(allowed_types)}"
        )
    
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large. Maximum size is 10MB")
    
    if len(content) < 100:
        raise HTTPException(status_code=400, detail="File too small. Minimum size is 100 bytes")
    
    start_time = time.time()
    chunks_count = await ai_core.process_and_store_document(
        content=content,
        filename=file.filename,
        user_id=user_id
    )
    processing_time = time.time() - start_time
    
    return {
        "success": True,
        "message": f"Document '{file.filename}' processed successfully",
        "chunks_created": chunks_count,
        "processing_time": round(processing_time, 2),
        "file_size": len(content)
    }

@app.post("/api/ask")
async def ask_question(
    question_data: Question,
    user_id: int = Depends(get_current_user)
):
    """Ask a question and get AI response"""
    if not question_data.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    start_time = time.time()
    
    full_response = ""
    async for chunk in ai_core.answer_question_stream(question_data.question, user_id):
        full_response += chunk
    
    response_time = time.time() - start_time
    
    db_manager.log_query(
        user_id=user_id,
        question=question_data.question,
        response=full_response,
        response_time=response_time,
        sources_count=1
    )
    
    return {
        "success": True,
        "question": question_data.question,
        "answer": full_response,
        "response_time": round(response_time, 2)
    }

@app.get("/api/ask-stream")
async def ask_question_stream(
    question: str,
    user_id: int = Depends(get_current_user)
):
    """Ask a question and get streaming AI response"""
    if not question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    async def generate_response():
        start_time = time.time()
        full_response = ""
        
        async for chunk in ai_core.answer_question_stream(question, user_id):
            full_response += chunk
            yield f"data: {json.dumps({'chunk': chunk})}\n\n"
            await asyncio.sleep(0.01)
        
        response_time = time.time() - start_time
        
        db_manager.log_query(
            user_id=user_id,
            question=question,
            response=full_response,
            response_time=response_time,
            sources_count=1
        )
        
        yield f"data: {json.dumps({'done': True, 'response_time': round(response_time, 2)})}\n\n"
    
    return StreamingResponse(
        generate_response(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
    )
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.get("/api/documents")
async def get_user_documents(user_id: int = Depends(get_current_user)):
    """Get user's uploaded documents"""
    documents = db_manager.get_user_documents(user_id)
    return {"success": True, "documents": documents, "total": len(documents)}

@app.get("/api/query-history")
async def get_query_history(limit: int = 20, user_id: int = Depends(get_current_user)):
    """Get user's query history"""
    history = db_manager.get_user_query_history(user_id, limit)
    return {"success": True, "history": history, "total": len(history)}

@app.get("/api/stats")
async def get_user_stats(user_id: int = Depends(get_current_user)):
    """Get user statistics"""
    query_stats = db_manager.get_query_stats(user_id)
    doc_stats = db_manager.get_document_stats(user_id)
    return {"success": True, "stats": {**query_stats, **doc_stats}}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)