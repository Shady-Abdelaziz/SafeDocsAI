import os
from datetime import datetime
from typing import AsyncGenerator
from pydantic import BaseModel

from document_processor import DocumentProcessor
from database import db_manager
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from langchain_community.vectorstores import Qdrant
from langchain_community.embeddings import OllamaEmbeddings
from langchain.memory import ConversationBufferWindowMemory
from langchain.chains import ConversationalRetrievalChain
from langchain_community.llms import Ollama
from langchain.prompts import PromptTemplate
from dotenv import load_dotenv

load_dotenv()

class Question(BaseModel):
    question: str

class AICore:
    def __init__(self):
        self.doc_processor = DocumentProcessor()
        self.qdrant_client = QdrantClient(
            host=os.getenv("QDRANT_HOST", "localhost"),
            port=int(os.getenv("QDRANT_PORT", "6333"))
        )
        
        self.embeddings = OllamaEmbeddings(
            model=os.getenv("EMBEDDING_MODEL", "nomic-embed-text"),
            base_url=os.getenv("OLLAMA_HOST", "http://localhost:11434")
        )
        
        self.llm = Ollama(
            model=os.getenv("LLM_MODEL", "llama3"),
            base_url=os.getenv("OLLAMA_HOST", "http://localhost:11434"),
            temperature=0.1
        )
        
        self.memories = {}
        
        self.prompt_template = PromptTemplate(
            input_variables=["context", "question", "chat_history"],
            template = """
                        You are a friendly AI Document Assistant — here to help the user quickly find answers from their provided documents.

                        Context from documents:
                        {context}

                        Chat History:
                        {chat_history}

                        User Question:
                        {question}

                        Instructions:
                        1. Answer only using the provided document context and chat history.
                        2. If the answer isn’t found in the documents, clearly say:
                        "Sorry, I couldn’t find this information in the provided documents."
                        3. When possible, mention which document or section the information came from.
                        4. Use a warm, professional, concise, and helpful tone.
                        5. Include light, relevant emojis in your response to make it more engaging (but don’t overuse them).
                        6. Always respond in the same language as the user's question (Arabic or English).
                        7. Do not use external knowledge — rely 100% on the uploaded documents.

                        Response:
                        """   )


    def _get_user_collection_name(self, user_id: int) -> str:
        """Get collection name for specific user"""
        return f"documents_user_{user_id}"

    def _ensure_user_collection(self, user_id: int):
        """Ensure user-specific collection exists"""
        collection_name = self._get_user_collection_name(user_id)
        
        try:
            collections = self.qdrant_client.get_collections()
            existing_collections = [c.name for c in collections.collections]
            
            if collection_name not in existing_collections:
                self.qdrant_client.create_collection(
                    collection_name=collection_name,
                    vectors_config=VectorParams(size=768, distance=Distance.COSINE)
                )
                print(f"✅ Created collection for user {user_id}")
            
        except Exception as e:
            print(f"Error ensuring collection for user {user_id}: {e}")

    async def process_and_store_document(self, content: bytes, filename: str, user_id: int) -> int:
        """Process and store document - Replace previous files for this user"""
        
        # FIRST: Delete all previous documents for this user
        await self._delete_user_documents(user_id)
        
        # Ensure user collection exists
        self._ensure_user_collection(user_id)
        
        # THEN: Process and store the new document
        chunks = self.doc_processor.process_document(content, filename)
        
        texts = []
        metadatas = []
        for i, chunk in enumerate(chunks):
            if len(chunk) > 50:
                texts.append(chunk)
                metadatas.append({
                    "user_id": user_id,
                    "filename": filename,
                    "chunk_index": i,
                    "timestamp": datetime.now().isoformat()
                })
        
        if texts:
            # Create user-specific vectorstore
            collection_name = self._get_user_collection_name(user_id)
            user_vectorstore = Qdrant(
                client=self.qdrant_client,
                collection_name=collection_name,
                embeddings=self.embeddings
            )
            
            user_vectorstore.add_texts(texts=texts, metadatas=metadatas)
            
            db_manager.add_document(
                user_id=user_id,
                filename=filename,
                original_filename=filename,
                file_size=len(content),
                chunks_count=len(texts)
            )

        return len(texts)

    async def _delete_user_documents(self, user_id: int):
        """Delete all documents and embeddings for a user using collection recreation"""
        try:
            collection_name = self._get_user_collection_name(user_id)
            
            # Simply delete and recreate the user's collection (most reliable method)
            try:
                self.qdrant_client.delete_collection(collection_name)
                print(f"✅ Deleted collection {collection_name}")
            except Exception as e:
                print(f"Collection {collection_name} didn't exist or couldn't be deleted: {e}")
            
            # Recreate empty collection
            self.qdrant_client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(size=768, distance=Distance.COSINE)
            )
            print(f"✅ Recreated empty collection {collection_name}")
            
            # Delete from SQL database
            deleted_count = db_manager.delete_user_documents(user_id)
            print(f"✅ Deleted {deleted_count} documents from SQL database for user {user_id}")
            
            # Clear user's memory
            if user_id in self.memories:
                del self.memories[user_id]
                print(f"✅ Cleared conversation memory for user {user_id}")
            
        except Exception as e:
            print(f"Error deleting user documents: {e}")
            raise e

    async def answer_question_stream(self, question: str, user_id: int) -> AsyncGenerator[str, None]:
        """Stream response to question with user-specific collection"""
        memory = self._get_or_create_memory(user_id)
        
        # Get user-specific vectorstore
        collection_name = self._get_user_collection_name(user_id)
        user_vectorstore = Qdrant(
            client=self.qdrant_client,
            collection_name=collection_name,
            embeddings=self.embeddings
        )
        
        # Enhanced retriever with better search parameters
        retriever = user_vectorstore.as_retriever(
            search_type="similarity_score_threshold",
            search_kwargs={
                "k": 10,  # Get top 10 most relevant chunks
                "score_threshold": 0.3,  # Lower threshold for more inclusive results
            }
        )
        
        chain = ConversationalRetrievalChain.from_llm(
            llm=self.llm,
            retriever=retriever,
            memory=memory,
            combine_docs_chain_kwargs={"prompt": self.prompt_template},
            return_source_documents=True,
            verbose=True  # Enable for debugging
        )
        
        try:
            response = await chain.acall({"question": question})
            
            if not response.get("source_documents"):
                yield "I couldn't find this information in your uploaded document. Please make sure you have uploaded a document first."
                return
            
            # Debug: Print source info
            source_docs = response["source_documents"]
            unique_files = set(doc.metadata.get("filename", "unknown") for doc in source_docs)
            print(f"Retrieved {len(source_docs)} chunks from files: {unique_files}")
            
            yield response["answer"]
            
            # Add source information
            if unique_files:
                yield f"\n\n📄 Source: {list(unique_files)[0]}"
                
        except Exception as e:
            print(f"Error in answer_question_stream: {e}")
            yield "Sorry, I encountered an error processing your request. Please make sure you have uploaded a document first."

    def _get_or_create_memory(self, user_id: int):
        """Get or create conversation memory for user"""
        if user_id not in self.memories:
            self.memories[user_id] = ConversationBufferWindowMemory(
                k=5,
                memory_key="chat_history",
                return_messages=True,
                output_key='answer',
                input_key='question'
            )
        return self.memories[user_id]

def init_db():
    """Initialize database"""
    db_manager.init_database()

def init_qdrant():
    """Initialize Qdrant - Create base collections directory"""
    client = QdrantClient(
        host=os.getenv("QDRANT_HOST", "localhost"),
        port=int(os.getenv("QDRANT_PORT", "6333"))
    )
    
    # No need to create a global documents collection anymore
    # User-specific collections will be created as needed
    print("✅ Qdrant client initialized - user collections will be created on demand")