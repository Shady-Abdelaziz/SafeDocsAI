import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from contextlib import contextmanager

class DatabaseManager:
    """Simple database manager for AI QA Service"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or os.path.join(os.getcwd(), 'qa_service.db')
        self.init_database()
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def init_database(self):
        """Initialize database tables"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Users table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Documents table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    filename TEXT NOT NULL,
                    original_filename TEXT NOT NULL,
                    file_size INTEGER NOT NULL,
                    chunks_count INTEGER NOT NULL,
                    upload_date TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                )
            ''')
            
            # Query logs table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS query_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    question TEXT NOT NULL,
                    response TEXT NOT NULL,
                    response_time REAL NOT NULL,
                    sources_count INTEGER DEFAULT 0,
                    timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                )
            ''')
            
            # Create indexes
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_documents_user_id ON documents(user_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_query_logs_user_id ON query_logs(user_id)')
            
            conn.commit()
        
        print("✅ Database initialized successfully")
    
    # User methods
    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get user by email"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    # Document methods
    def add_document(self, user_id: int, filename: str, original_filename: str, 
                     file_size: int, chunks_count: int) -> int:
        """Add document metadata"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO documents (user_id, filename, original_filename, file_size, chunks_count)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, filename, original_filename, file_size, chunks_count))
            document_id = cursor.lastrowid
            conn.commit()
            return document_id
    
    def get_user_documents(self, user_id: int) -> List[Dict[str, Any]]:
        """Get all documents for a user"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM documents 
                WHERE user_id = ? 
                ORDER BY upload_date DESC
            ''', (user_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    def delete_user_documents(self, user_id: int) -> int:
        """Delete all documents for a user - NEW METHOD"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get count of documents to be deleted
            cursor.execute('SELECT COUNT(*) FROM documents WHERE user_id = ?', (user_id,))
            count = cursor.fetchone()[0]
            
            # Delete documents
            cursor.execute('DELETE FROM documents WHERE user_id = ?', (user_id,))
            conn.commit()
            
            return count
    
    def delete_document_by_id(self, document_id: int, user_id: int) -> bool:
        """Delete a specific document by ID for a user - NEW METHOD"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'DELETE FROM documents WHERE id = ? AND user_id = ?', 
                (document_id, user_id)
            )
            conn.commit()
            return cursor.rowcount > 0
    
    # Query logging (main requirement)
    def log_query(self, user_id: int, question: str, response: str, 
                  response_time: float, sources_count: int = 0):
        """Log a user query - Main requirement from assignment"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO query_logs (user_id, question, response, response_time, sources_count)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, question, response, response_time, sources_count))
            conn.commit()
    
    def get_user_query_history(self, user_id: int, limit: int = 20) -> List[Dict[str, Any]]:
        """Get query history for a user"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM query_logs 
                WHERE user_id = ? 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (user_id, limit))
            return [dict(row) for row in cursor.fetchall()]
    
    # Stats methods
    def get_query_stats(self, user_id: int) -> Dict[str, Any]:
        """Get basic query statistics for a user"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT 
                    COUNT(*) as query_count,
                    COALESCE(AVG(response_time), 0) as avg_response_time
                FROM query_logs 
                WHERE user_id = ?
            ''', (user_id,))
            
            row = cursor.fetchone()
            return {
                'total_queries': row[0],
                'average_response_time': round(row[1], 3)
            }
    
    def get_document_stats(self, user_id: int) -> Dict[str, Any]:
        """Get document statistics for a user"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT 
                    COUNT(*) as document_count,
                    COALESCE(SUM(file_size), 0) as total_file_size,
                    COALESCE(SUM(chunks_count), 0) as total_chunks
                FROM documents 
                WHERE user_id = ?
            ''', (user_id,))
            
            row = cursor.fetchone()
            return {
                'document_count': row[0],
                'total_file_size': row[1],
                'total_chunks': row[2]
            }

# Global database instance
db_manager = DatabaseManager()