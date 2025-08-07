from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List, Optional
import uvicorn
import os
from datetime import datetime, timedelta
import jwt
from passlib.context import CryptContext

# Import our modules
from database import get_db, engine, Base
from models import User, Domain, Conversation, Message, Document
from schemas import (
    UserCreate, UserResponse, UserLogin,
    DomainCreate, DomainResponse,
    ConversationCreate, ConversationResponse,
    MessageCreate, MessageResponse,
    DocumentCreate, DocumentResponse
)
from services.auth_service import AuthService
from services.domain_service import DomainService
from services.conversation_service import ConversationService
from services.document_service import DocumentService

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Domain AI System",
    description="Domain-specific expert conversational AI system with switchable knowledge bases",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Security
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency injection
def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(db, pwd_context)

def get_domain_service(db: Session = Depends(get_db)) -> DomainService:
    return DomainService(db)

def get_conversation_service(db: Session = Depends(get_db)) -> ConversationService:
    return ConversationService(db)

def get_document_service(db: Session = Depends(get_db)) -> DocumentService:
    return DocumentService(db)

# Authentication dependency
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    auth_service: AuthService = Depends(get_auth_service)
) -> User:
    try:
        user = auth_service.verify_token(credentials.credentials)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )

# Health check endpoint
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "version": "1.0.0"
    }

# Authentication endpoints
@app.post("/api/auth/register", response_model=UserResponse)
async def register(
    user_data: UserCreate,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Register a new user"""
    return auth_service.register_user(user_data)

@app.post("/api/auth/login")
async def login(
    user_data: UserLogin,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Login user and return JWT token"""
    return auth_service.login_user(user_data)

@app.get("/api/auth/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """Get current user information"""
    return current_user

# Domain endpoints
@app.get("/api/domains", response_model=List[DomainResponse])
async def get_domains(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all available domains"""
    domain_service = DomainService(db)
    return domain_service.get_domains()

@app.post("/api/domains", response_model=DomainResponse)
async def create_domain(
    domain_data: DomainCreate,
    domain_service: DomainService = Depends(get_domain_service),
    current_user: User = Depends(get_current_user)
):
    """Create a new domain (Admin only)"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can create domains"
        )
    return domain_service.create_domain(domain_data)

# Conversation endpoints
@app.get("/api/conversations", response_model=List[ConversationResponse])
async def get_conversations(
    conversation_service: ConversationService = Depends(get_conversation_service),
    current_user: User = Depends(get_current_user)
):
    """Get user's conversations"""
    return conversation_service.get_user_conversations(current_user.id)

@app.post("/api/conversations", response_model=ConversationResponse)
async def create_conversation(
    conversation_data: ConversationCreate,
    conversation_service: ConversationService = Depends(get_conversation_service),
    current_user: User = Depends(get_current_user)
):
    """Create a new conversation"""
    return conversation_service.create_conversation(current_user.id, conversation_data)

@app.get("/api/conversations/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: str,
    conversation_service: ConversationService = Depends(get_conversation_service),
    current_user: User = Depends(get_current_user)
):
    """Get specific conversation with messages"""
    return conversation_service.get_conversation(conversation_id, current_user.id)

# Message endpoints
@app.post("/api/conversations/{conversation_id}/messages", response_model=MessageResponse)
async def send_message(
    conversation_id: str,
    message_data: MessageCreate,
    conversation_service: ConversationService = Depends(get_conversation_service),
    current_user: User = Depends(get_current_user)
):
    """Send a message in a conversation"""
    return conversation_service.send_message(conversation_id, current_user.id, message_data)

# Document endpoints
@app.get("/api/documents/{domain_id}", response_model=List[DocumentResponse])
async def get_domain_documents(
    domain_id: str,
    document_service: DocumentService = Depends(get_document_service),
    current_user: User = Depends(get_current_user)
):
    """Get documents for a specific domain"""
    return document_service.get_domain_documents(domain_id)

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 