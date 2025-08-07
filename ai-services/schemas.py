from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID

class BaseSchema(BaseModel):
    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v)
        }

# Embedding schemas
class EmbeddingRequest(BaseSchema):
    text: str = Field(..., min_length=1, max_length=10000)
    model_name: str = Field(default="BAAI/bge-base-en-v1.5")

class EmbeddingResponse(BaseSchema):
    embedding: List[float]
    model_name: str
    dimensions: int

# RAG schemas
class RAGRequest(BaseSchema):
    query: str = Field(..., min_length=1, max_length=5000)
    domain_id: Optional[UUID] = None
    conversation_id: Optional[UUID] = None
    max_results: int = Field(default=5, ge=1, le=20)
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)

class RAGResponse(BaseSchema):
    response: str
    context_sources: List[Dict[str, Any]] = []
    confidence_score: float = Field(ge=0.0, le=1.0)
    processing_time: float
    metadata: Dict[str, Any] = {}

# Document processing schemas
class DocumentProcessRequest(BaseSchema):
    file_path: str
    file_type: str
    domain_id: Optional[UUID] = None
    chunk_size: int = Field(default=1000, ge=100, le=5000)
    chunk_overlap: int = Field(default=200, ge=0, le=1000)

class DocumentProcessResponse(BaseSchema):
    text_content: str
    chunks: List[str]
    metadata: Dict[str, Any] = {}
    processing_time: float
    word_count: int
    chunk_count: int

# Vector database schemas
class VectorSearchRequest(BaseSchema):
    query_vector: List[float]
    collection_name: str
    top_k: int = Field(default=10, ge=1, le=100)
    score_threshold: float = Field(default=0.5, ge=0.0, le=1.0)

class VectorSearchResponse(BaseSchema):
    results: List[Dict[str, Any]]

class VectorUpsertRequest(BaseSchema):
    vectors: List[Dict[str, Any]]
    collection_name: str

# AI Service schemas
class HealthCheck(BaseSchema):
    status: str
    timestamp: datetime
    version: str
    services: Dict[str, str]

class ErrorResponse(BaseSchema):
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

# Model schemas
class EmbeddingModel(BaseSchema):
    id: UUID
    text: str
    embedding_vector: List[float]
    model_name: str
    domain_id: Optional[UUID]
    metadata: Dict[str, Any]
    created_at: datetime

class VectorCollectionModel(BaseSchema):
    id: UUID
    name: str
    description: Optional[str]
    domain_id: Optional[UUID]
    embedding_model: str
    vector_dimensions: int
    metadata: Dict[str, Any]
    is_active: bool
    created_at: datetime
    updated_at: datetime

class DocumentChunkModel(BaseSchema):
    id: UUID
    document_id: UUID
    chunk_text: str
    chunk_index: int
    embedding_vector: Optional[List[float]]
    metadata: Dict[str, Any]
    created_at: datetime

class RAGSessionModel(BaseSchema):
    id: UUID
    conversation_id: UUID
    domain_id: UUID
    query: str
    response: str
    context_sources: List[Dict[str, Any]]
    metadata: Dict[str, Any]
    created_at: datetime 