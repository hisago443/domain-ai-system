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
    embedding_metadata = Column(JSON, default={})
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
    collection_metadata = Column(JSON, default={})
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
    chunk_metadata = Column(JSON, default={})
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
    session_metadata = Column(JSON, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    __table_args__ = (
        Index('idx_rag_conversation', 'conversation_id'),
        Index('idx_rag_domain', 'domain_id'),
        Index('idx_rag_created', 'created_at'),
    )

class Document(Base):
    """Model for storing documents"""
    __tablename__ = "documents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    domain_id = Column(UUID(as_uuid=True), ForeignKey("domains.id"), nullable=True)
    document_type = Column(String(50), nullable=False)
    document_metadata = Column(JSON, default={})
    is_processed = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    chunks = relationship("DocumentChunk", backref="document", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_documents_domain', 'domain_id'),
        Index('idx_documents_type', 'document_type'),
        Index('idx_documents_processed', 'is_processed'),
        Index('idx_documents_created', 'created_at'),
    )

class Domain(Base):
    """Model for storing knowledge domains"""
    __tablename__ = "domains"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    icon = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    domain_metadata = Column(JSON, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    documents = relationship("Document", backref="domain")
    embeddings = relationship("Embedding", backref="domain")
    collections = relationship("VectorCollection", backref="domain")
    
    __table_args__ = (
        Index('idx_domains_name', 'name'),
        Index('idx_domains_active', 'is_active'),
        Index('idx_domains_created', 'created_at'),
    )