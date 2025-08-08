from langchain_experimental.text_splitter import SemanticChunker
from langchain_community.embeddings import OllamaEmbeddings
from docling.document_converter import DocumentConverter
from typing import List
import os
import tempfile
from dotenv import load_dotenv

load_dotenv()

class DocumentProcessor:
    """Process documents and create semantic text chunks"""
    
    def __init__(self):
        self.ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        self.embedding_model = os.getenv("EMBEDDING_MODEL", "nomic-embed-text:latest")
        
        self.embeddings = OllamaEmbeddings(
            model=self.embedding_model,
            base_url=self.ollama_host
        )
        
        self.semantic_chunker = SemanticChunker(
            embeddings=self.embeddings,
            breakpoint_threshold_type="percentile",
            breakpoint_threshold_amount=50,
        )
        
        self.docling_converter = DocumentConverter()
    
    def process_document(self, content: bytes, filename: str) -> List[str]:
        """Process document content and return text chunks"""
        file_ext = os.path.splitext(filename)[1].lower()
        
        if file_ext == '.txt':
            text = self._process_txt_file(content)
        elif file_ext == '.pdf':
            text = self._process_pdf_file(content)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
        
        if not text or len(text.strip()) < 50:
            raise ValueError("Insufficient text content extracted from document")
        
        chunks = self._create_chunks(text)
        
        if not chunks:
            raise ValueError(f"Failed to create valid chunks from {filename}")
        
        return chunks
    
    def _create_chunks(self, text: str) -> List[str]:
        """Create chunks using semantic chunker"""
        try:
            chunks = self.semantic_chunker.split_text(text)
            processed_chunks = [chunk.strip() for chunk in chunks if len(chunk.strip()) >= 100]
            return processed_chunks if processed_chunks else [text.strip()]
        except Exception as e:
            print(f"Semantic chunker failed: {e}, returning original text")
            return [text.strip()]
    
    def _process_txt_file(self, content: bytes) -> str:
        """Process TXT file directly"""
        try:
            return content.decode('utf-8').strip()
        except UnicodeDecodeError:
            try:
                return content.decode('latin-1').strip()
            except UnicodeDecodeError:
                raise ValueError("Could not decode text file content")
    
    def _process_pdf_file(self, content: bytes) -> str:
        """Process PDF using docling"""
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp_file:
            tmp_file.write(content)
            tmp_path = tmp_file.name
        
        try:
            result = self.docling_converter.convert(tmp_path)
            return result.document.export_to_markdown()
        finally:
            os.unlink(tmp_path)