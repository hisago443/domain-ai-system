from sqlalchemy import Column, String, DateTime, Text, Integer, ForeignKey, Boolean, JSON, Index
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID, ARRAY, FLOAT
from sqlalchemy.sql import func
from database import Base
import uuid
from datetime import datetime

class Embedding(Base):
    """Model for storing text embeddings"""
    __tablename__ = "embeddings"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    text = Column(Text, nullable=False)
    embedding_vector = Column(ARRAY(FLOAT), nullable=False)
    model_name = Column(String(100), nullable=False)
    domain_id = Column(UUID(as_uuid=True), ForeignKey("domains.id"), nullable=True)
    metadata = Column(JSON, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    __table_args__ = (
        Index('idx_embeddings_model', 'model_name'),
        Index('idx_embeddings_domain', 'domain_id'),
        Index('idx_embeddings_created', 'created_at'),
    )

class VectorCollection(Base):
    """Model for managing vector collections"""
    __tablename__ = "vector_collections"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    domain_id = Column(UUID(as_uuid=True), ForeignKey("domains.id"), nullable=True)
    embedding_model = Column(String(100), nullable=False)
    vector_dimensions = Column(Integer, nullable=False)
    metadata = Column(JSON, default={})
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    __table_args__ = (
        Index('idx_collections_name', 'name'),
        Index('idx_collections_domain', 'domain_id'),
        Index('idx_collections_active', 'is_active'),
    )

class DocumentChunk(Base):
    """Model for storing document chunks with embeddings"""
    __tablename__ = "document_chunks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False)
    chunk_text = Column(Text, nullable=False)
    chunk_index = Column(Integer, nullable=False)
    embedding_vector = Column(ARRAY(FLOAT), nullable=True)
    metadata = Column(JSON, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    __table_args__ = (
        Index('idx_chunks_document', 'document_id'),
        Index('idx_chunks_index', 'chunk_index'),
        Index('idx_chunks_created', 'created_at'),
    )

class RAGSession(Base):
    """Model for tracking RAG conversation sessions"""
    __tablename__ = "rag_sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey("conversations.id"), nullable=False)
    domain_id = Column(UUID(as_uuid=True), ForeignKey("domains.id"), nullable=False)
    query = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    context_sources = Column(JSON, default=[])
    metadata = Column(JSON, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    __table_args__ = (
        Index('idx_rag_conversation', 'conversation_id'),
        Index('idx_rag_domain', 'domain_id'),
        Index('idx_rag_created', 'created_at'),
    ) 