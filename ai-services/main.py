#!/usr/bin/env python3
"""
AI Services - Main Application
Handles embedding generation, RAG pipeline, document processing, and vector database operations
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import uvicorn
import os
from datetime import datetime
import logging

# Import our modules
from database import get_db
from models import Document, Domain
from schemas import (
    EmbeddingRequest, EmbeddingResponse,
    RAGRequest, RAGResponse,
    DocumentProcessRequest, DocumentProcessResponse,
    VectorSearchRequest, VectorSearchResponse
)
from services.embedding_service import EmbeddingService
from services.rag_service import RAGService
from services.document_processor import DocumentProcessor
from services.vector_service import VectorService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Services",
    description="AI services for domain-specific expert conversational AI system",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Service dependencies
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService()

def get_rag_service() -> RAGService:
    return RAGService()

def get_document_processor() -> DocumentProcessor:
    return DocumentProcessor()

def get_vector_service() -> VectorService:
    return VectorService()

# Health check endpoint
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "version": "1.0.0",
        "services": {
            "embedding": "available",
            "rag": "available",
            "document_processor": "available",
            "vector": "available"
        }
    }

# Embedding endpoints
@app.post("/embeddings/generate", response_model=EmbeddingResponse)
async def generate_embedding(
    request: EmbeddingRequest,
    embedding_service: EmbeddingService = Depends(get_embedding_service)
):
    """Generate embeddings for text using the specified model"""
    try:
        embedding = await embedding_service.generate_embedding(
            text=request.text,
            model_name=request.model_name
        )
        return EmbeddingResponse(
            embedding=embedding,
            model_name=request.model_name,
            dimensions=len(embedding)
        )
    except Exception as e:
        logger.error(f"Error generating embedding: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/embeddings/batch", response_model=List[EmbeddingResponse])
async def generate_batch_embeddings(
    texts: List[str],
    model_name: str = "BAAI/bge-base-en-v1.5",
    embedding_service: EmbeddingService = Depends(get_embedding_service)
):
    """Generate embeddings for multiple texts"""
    try:
        embeddings = await embedding_service.generate_batch_embeddings(
            texts=texts,
            model_name=model_name
        )
        return [
            EmbeddingResponse(
                embedding=emb,
                model_name=model_name,
                dimensions=len(emb)
            )
            for emb in embeddings
        ]
    except Exception as e:
        logger.error(f"Error generating batch embeddings: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# RAG endpoints
@app.post("/rag/query", response_model=RAGResponse)
async def rag_query(
    request: RAGRequest,
    rag_service: RAGService = Depends(get_rag_service)
):
    """Process a RAG query with context retrieval and LLM response"""
    try:
        response = await rag_service.process_query(
            query=request.query,
            domain_id=request.domain_id,
            max_results=request.max_results,
            temperature=request.temperature
        )
        return response
    except Exception as e:
        logger.error(f"Error processing RAG query: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/rag/chat", response_model=RAGResponse)
async def rag_chat(
    request: RAGRequest,
    rag_service: RAGService = Depends(get_rag_service)
):
    """Process a chat message with conversation context"""
    try:
        response = await rag_service.process_chat(
            message=request.query,
            domain_id=request.domain_id,
            conversation_id=request.conversation_id,
            max_results=request.max_results,
            temperature=request.temperature
        )
        return response
    except Exception as e:
        logger.error(f"Error processing chat: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Document processing endpoints
@app.post("/documents/process", response_model=DocumentProcessResponse)
async def process_document(
    file: UploadFile = File(...),
    domain_id: Optional[str] = None,
    document_processor: DocumentProcessor = Depends(get_document_processor)
):
    """Process uploaded document and extract text content"""
    try:
        # Save uploaded file temporarily
        file_path = f"/tmp/{file.filename}"
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Process the document
        result = await document_processor.process_document(
            file_path=file_path,
            file_type=file.content_type,
            domain_id=domain_id
        )
        
        # Clean up temporary file
        os.remove(file_path)
        
        return result
    except Exception as e:
        logger.error(f"Error processing document: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/documents/extract-chunks", response_model=List[str])
async def extract_chunks(
    text: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
    document_processor: DocumentProcessor = Depends(get_document_processor)
):
    """Extract text chunks from document content"""
    try:
        chunks = await document_processor.extract_chunks(
            text=text,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
        return chunks
    except Exception as e:
        logger.error(f"Error extracting chunks: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Vector database endpoints
@app.post("/vectors/search", response_model=VectorSearchResponse)
async def vector_search(
    request: VectorSearchRequest,
    vector_service: VectorService = Depends(get_vector_service)
):
    """Search for similar vectors in the database"""
    try:
        results = await vector_service.search_vectors(
            query_vector=request.query_vector,
            collection_name=request.collection_name,
            top_k=request.top_k,
            score_threshold=request.score_threshold
        )
        return VectorSearchResponse(results=results)
    except Exception as e:
        logger.error(f"Error searching vectors: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/vectors/upsert")
async def upsert_vectors(
    vectors: List[Dict[str, Any]],
    collection_name: str,
    vector_service: VectorService = Depends(get_vector_service)
):
    """Upsert vectors into the database"""
    try:
        await vector_service.upsert_vectors(
            vectors=vectors,
            collection_name=collection_name
        )
        return {"status": "success", "message": f"Upserted {len(vectors)} vectors"}
    except Exception as e:
        logger.error(f"Error upserting vectors: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/vectors/collection/{collection_name}")
async def delete_collection(
    collection_name: str,
    vector_service: VectorService = Depends(get_vector_service)
):
    """Delete a vector collection"""
    try:
        await vector_service.delete_collection(collection_name=collection_name)
        return {"status": "success", "message": f"Deleted collection: {collection_name}"}
    except Exception as e:
        logger.error(f"Error deleting collection: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    ) 