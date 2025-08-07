from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID
import re

# Base schemas
class BaseSchema(BaseModel):
    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v)
        }

# User schemas
class UserBase(BaseSchema):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100)
    role: str = Field(default="standard", pattern="^(admin|domain_expert|standard|guest)$")

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=100)
    
    @validator('password')
    def validate_password(cls, v):
        if not re.match(r'^(?=.*[A-Za-z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{8,}$', v):
            raise ValueError('Password must contain at least 8 characters, one letter, one number, and one special character')
        return v

class UserLogin(BaseSchema):
    email: EmailStr
    password: str

class UserResponse(UserBase):
    id: UUID
    is_active: bool
    preferences: Dict[str, Any] = {}
    created_at: datetime
    updated_at: datetime

class UserUpdate(BaseSchema):
    username: Optional[str] = Field(None, min_length=3, max_length=100)
    email: Optional[EmailStr] = None
    role: Optional[str] = Field(None, pattern="^(admin|domain_expert|standard|guest)$")
    is_active: Optional[bool] = None
    preferences: Optional[Dict[str, Any]] = None

# Domain schemas
class DomainBase(BaseSchema):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    domain_type: str = Field(..., pattern="^(legal|financial|medical|hr|technical)$")
    config: Dict[str, Any] = {}

class DomainCreate(DomainBase):
    pass

class DomainResponse(DomainBase):
    id: UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime

class DomainUpdate(BaseSchema):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    domain_type: Optional[str] = Field(None, pattern="^(legal|financial|medical|hr|technical)$")
    config: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None

# Conversation schemas
class ConversationBase(BaseSchema):
    title: Optional[str] = Field(None, max_length=255)
    domain_id: UUID
    conversation_metadata: Dict[str, Any] = {}

class ConversationCreate(ConversationBase):
    pass

class ConversationResponse(ConversationBase):
    id: UUID
    user_id: UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime
    message_count: Optional[int] = None

class ConversationUpdate(BaseSchema):
    title: Optional[str] = Field(None, max_length=255)
    is_active: Optional[bool] = None
    conversation_metadata: Optional[Dict[str, Any]] = None

# Message schemas
class MessageBase(BaseSchema):
    content: str = Field(..., min_length=1)
    role: str = Field(..., pattern="^(user|assistant|system)$")
    message_metadata: Dict[str, Any] = {}

class MessageCreate(MessageBase):
    pass

class MessageResponse(MessageBase):
    id: UUID
    conversation_id: UUID
    created_at: datetime

class MessageUpdate(BaseSchema):
    content: Optional[str] = Field(None, min_length=1)
    message_metadata: Optional[Dict[str, Any]] = None

# Document schemas
class DocumentBase(BaseSchema):
    title: str = Field(..., min_length=1, max_length=255)
    domain_id: UUID
    file_type: str = Field(..., pattern="^(pdf|docx|txt|html|md)$")
    document_metadata: Dict[str, Any] = {}

class DocumentCreate(DocumentBase):
    pass

class DocumentResponse(DocumentBase):
    id: UUID
    content: Optional[str] = None
    file_path: Optional[str] = None
    file_size: Optional[int] = None
    vector_id: Optional[str] = None
    processed_at: Optional[datetime] = None
    is_processed: bool
    created_at: datetime
    updated_at: datetime

class DocumentUpdate(BaseSchema):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    content: Optional[str] = None
    document_metadata: Optional[Dict[str, Any]] = None
    is_processed: Optional[bool] = None

# Authentication schemas
class Token(BaseSchema):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse

class TokenData(BaseSchema):
    user_id: Optional[UUID] = None
    email: Optional[str] = None

# Chat schemas
class ChatMessage(BaseSchema):
    content: str = Field(..., min_length=1)
    role: str = Field(..., pattern="^(user|assistant)$")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = {}

class ChatRequest(BaseSchema):
    message: str = Field(..., min_length=1)
    conversation_id: Optional[UUID] = None
    domain_id: UUID
    stream: bool = False

class ChatResponse(BaseSchema):
    message: str
    sources: List[Dict[str, Any]] = []
    conversation_id: UUID
    domain_id: UUID
    timestamp: datetime = Field(default_factory=datetime.utcnow)

# File upload schemas
class FileUpload(BaseSchema):
    filename: str
    file_type: str = Field(..., pattern="^(pdf|docx|txt|html|md)$")
    file_size: int
    domain_id: UUID

class FileUploadResponse(BaseSchema):
    id: UUID
    filename: str
    status: str  # uploaded, processing, completed, failed
    message: Optional[str] = None

# Search schemas
class SearchRequest(BaseSchema):
    query: str = Field(..., min_length=1)
    domain_id: UUID
    limit: int = Field(default=10, ge=1, le=50)
    filters: Optional[Dict[str, Any]] = None

class SearchResult(BaseSchema):
    id: UUID
    title: str
    content: str
    score: float
    metadata: Dict[str, Any] = {}

class SearchResponse(BaseSchema):
    results: List[SearchResult]
    total: int
    query: str
    domain_id: UUID

# Health check schemas
class HealthCheck(BaseSchema):
    status: str
    timestamp: datetime
    version: str
    services: Dict[str, str] = {}

# Error schemas
class ErrorResponse(BaseSchema):
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow) 