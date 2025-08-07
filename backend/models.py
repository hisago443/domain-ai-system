from sqlalchemy import Column, String, DateTime, Text, Integer, ForeignKey, Boolean, JSON, Index
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from database import Base
import uuid
from datetime import datetime

class User(Base):
    """User model for authentication and authorization"""
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), default="standard", nullable=False)  # admin, domain_expert, standard, guest
    is_active = Column(Boolean, default=True, nullable=False)
    preferences = Column(JSON, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    conversations = relationship("Conversation", back_populates="user", cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index('idx_users_email', 'email'),
        Index('idx_users_role', 'role'),
        Index('idx_users_created_at', 'created_at'),
    )

class Domain(Base):
    """Domain model for different knowledge bases"""
    __tablename__ = "domains"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    domain_type = Column(String(50), nullable=False)  # legal, financial, medical, hr, technical
    config = Column(JSON, default={})  # Domain-specific configuration
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    conversations = relationship("Conversation", back_populates="domain", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="domain", cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index('idx_domains_name', 'name'),
        Index('idx_domains_type', 'domain_type'),
        Index('idx_domains_active', 'is_active'),
    )

class Conversation(Base):
    """Conversation model for chat sessions"""
    __tablename__ = "conversations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    domain_id = Column(UUID(as_uuid=True), ForeignKey("domains.id"), nullable=False)
    title = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    conversation_metadata = Column(JSON, default={})  # Additional conversation metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="conversations")
    domain = relationship("Domain", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan", order_by="Message.created_at")
    
    # Indexes
    __table_args__ = (
        Index('idx_conversations_user_domain', 'user_id', 'domain_id'),
        Index('idx_conversations_created_at', 'created_at'),
        Index('idx_conversations_active', 'is_active'),
    )

class Message(Base):
    """Message model for chat messages"""
    __tablename__ = "messages"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey("conversations.id"), nullable=False)
    content = Column(Text, nullable=False)
    role = Column(String(20), nullable=False)  # user, assistant, system
    message_metadata = Column(JSON, default={})  # Message metadata (sources, confidence, etc.)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    conversation = relationship("Conversation", back_populates="messages")
    
    # Indexes
    __table_args__ = (
        Index('idx_messages_conversation', 'conversation_id', 'created_at'),
        Index('idx_messages_role', 'role'),
        Index('idx_messages_created_at', 'created_at'),
    )

class Document(Base):
    """Document model for knowledge base documents"""
    __tablename__ = "documents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    domain_id = Column(UUID(as_uuid=True), ForeignKey("domains.id"), nullable=False)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=True)  # Processed text content
    file_path = Column(String(500), nullable=True)  # Original file path
    file_type = Column(String(50), nullable=False)  # pdf, docx, txt, html, md
    file_size = Column(Integer, nullable=True)  # File size in bytes
    vector_id = Column(String(255), nullable=True)  # Reference to vector database
    processed_at = Column(DateTime(timezone=True), nullable=True)
    is_processed = Column(Boolean, default=False, nullable=False)
    document_metadata = Column(JSON, default={})  # Document metadata (author, date, etc.)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    domain = relationship("Domain", back_populates="documents")
    
    # Indexes
    __table_args__ = (
        Index('idx_documents_domain', 'domain_id', 'processed_at'),
        Index('idx_documents_type', 'file_type'),
        Index('idx_documents_processed', 'is_processed'),
        Index('idx_documents_created_at', 'created_at'),
    ) 