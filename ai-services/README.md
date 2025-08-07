# AI Services

The AI Services module provides the core artificial intelligence capabilities for the domain-specific expert conversational AI system. This includes embedding generation, RAG (Retrieval-Augmented Generation), document processing, and vector database operations.

## 🏗️ Architecture

The AI Services are built with a modular architecture:

```
ai-services/
├── main.py                 # FastAPI application entry point
├── database.py             # Database configuration
├── models.py               # AI-specific database models
├── schemas.py              # Pydantic schemas for API
├── services/               # Core AI services
│   ├── embedding_service.py    # Text embedding generation
│   ├── rag_service.py          # RAG pipeline
│   ├── document_processor.py   # Document processing
│   └── vector_service.py       # Vector database operations
├── requirements.txt        # Python dependencies
├── test_ai_services.py    # Comprehensive test suite
└── README.md              # This file
```

## 🚀 Quick Start

### Prerequisites

1. **Python 3.11+**
2. **PostgreSQL** with pgvector extension
3. **Redis** (for caching)
4. **Qdrant** (vector database)
5. **Ollama** (local LLM inference)

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your configuration

# Initialize database
python init_db.py

# Run tests
python test_ai_services.py

# Start the service
python main.py
```

## 🔧 Core Services

### 1. Embedding Service (`embedding_service.py`)

Handles text embedding generation using sentence-transformers.

**Features:**
- Multiple embedding models support (BAAI/bge-base-en-v1.5, all-MiniLM-L6-v2, etc.)
- Batch embedding generation
- Model information and statistics
- Similarity search capabilities

**Usage:**
```python
from services.embedding_service import EmbeddingService

service = EmbeddingService()

# Generate single embedding
embedding = await service.generate_embedding("Your text here")

# Generate batch embeddings
embeddings = await service.generate_batch_embeddings(["Text 1", "Text 2", "Text 3"])
```

### 2. RAG Service (`rag_service.py`)

Implements Retrieval-Augmented Generation using LangChain and Ollama.

**Features:**
- Context retrieval from vector database
- LLM response generation
- Conversation history support
- Domain-specific configurations
- Confidence scoring

**Usage:**
```python
from services.rag_service import RAGService

service = RAGService()

# Process RAG query
response = await service.process_query(
    query="What is artificial intelligence?",
    domain_id=domain_uuid,
    max_results=5
)

# Process chat message
chat_response = await service.process_chat(
    message="Tell me about machine learning",
    conversation_id=conversation_uuid
)
```

### 3. Document Processor (`document_processor.py`)

Handles multi-format document processing and text extraction.

**Supported Formats:**
- PDF (using PyPDF2)
- DOCX (using python-docx)
- Excel (using openpyxl)
- Plain text files

**Features:**
- Text extraction and cleaning
- Automatic chunking with overlap
- Embedding generation for chunks
- Metadata extraction

**Usage:**
```python
from services.document_processor import DocumentProcessor

processor = DocumentProcessor()

# Process document
result = await processor.process_document(
    file_path="/path/to/document.pdf",
    file_type="application/pdf",
    domain_id=domain_uuid
)

# Extract chunks from text
chunks = await processor.extract_chunks(
    text="Your long text here",
    chunk_size=1000,
    chunk_overlap=200
)
```

### 4. Vector Service (`vector_service.py`)

Manages vector database operations using Qdrant.

**Features:**
- Collection management
- Vector upserting and searching
- Similarity search with scoring
- Collection statistics
- Health monitoring

**Usage:**
```python
from services.vector_service import VectorService

service = VectorService()

# Create collection
await service.create_collection("my_collection", vector_size=768)

# Upsert vectors
vectors = [
    {"id": "1", "vector": [0.1, 0.2, ...], "text": "Document content"}
]
await service.upsert_vectors(vectors, "my_collection")

# Search vectors
results = await service.search_vectors(
    query_vector=[0.1, 0.2, ...],
    collection_name="my_collection",
    top_k=10
)
```

## 📊 API Endpoints

### Health Check
- `GET /health` - Service health status

### Embeddings
- `POST /embeddings/generate` - Generate single embedding
- `POST /embeddings/batch` - Generate batch embeddings

### RAG
- `POST /rag/query` - Process RAG query
- `POST /rag/chat` - Process chat message

### Document Processing
- `POST /documents/process` - Process uploaded document
- `POST /documents/extract-chunks` - Extract text chunks

### Vector Database
- `POST /vectors/search` - Search vectors
- `POST /vectors/upsert` - Upsert vectors
- `DELETE /vectors/collection/{name}` - Delete collection

## 🗄️ Database Models

### Embedding
- `id`: UUID primary key
- `text`: Original text
- `embedding_vector`: Vector array
- `model_name`: Embedding model used
- `domain_id`: Associated domain
- `metadata`: Additional metadata

### VectorCollection
- `id`: UUID primary key
- `name`: Collection name
- `description`: Collection description
- `domain_id`: Associated domain
- `embedding_model`: Model used
- `vector_dimensions`: Vector size
- `metadata`: Configuration

### DocumentChunk
- `id`: UUID primary key
- `document_id`: Associated document
- `chunk_text`: Chunk content
- `chunk_index`: Chunk order
- `embedding_vector`: Chunk embedding
- `metadata`: Chunk metadata

### RAGSession
- `id`: UUID primary key
- `conversation_id`: Associated conversation
- `domain_id`: Associated domain
- `query`: Original query
- `response`: Generated response
- `context_sources`: Retrieved context
- `metadata`: Session metadata

## 🔧 Configuration

### Environment Variables

```bash
# Database
AI_DATABASE_URL=postgresql://user:pass@localhost:5432/domain_ai

# Qdrant
QDRANT_HOST=localhost
QDRANT_PORT=6333

# Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:1b

# Embedding Models
DEFAULT_EMBEDDING_MODEL=BAAI/bge-base-en-v1.5
```

### Model Configuration

Each domain can have specific AI model configurations:

```json
{
  "embedding_model": "BAAI/bge-base-en-v1.5",
  "llm_model": "llama3.2:1b",
  "max_context_length": 4096,
  "temperature": 0.7,
  "system_prompt": "You are a legal expert assistant..."
}
```

## 🧪 Testing

Run the comprehensive test suite:

```bash
python test_ai_services.py
```

The test suite covers:
- ✅ Import validation
- ✅ Embedding service functionality
- ✅ Document processor capabilities
- ✅ Vector service operations
- ✅ RAG service processing
- ✅ FastAPI app creation

## 📈 Monitoring

### Health Checks
- Service availability
- Model loading status
- Database connectivity
- Vector database health

### Metrics
- Embedding generation time
- RAG processing time
- Document processing statistics
- Vector search performance

## 🔒 Security

- Input validation using Pydantic schemas
- Rate limiting on API endpoints
- Secure file upload handling
- Environment variable configuration

## 🚀 Deployment

### Docker
```bash
# Build image
docker build -f Dockerfile.dev -t ai-services:dev .

# Run container
docker run -p 8001:8001 ai-services:dev
```

### Production
```bash
# Use production Dockerfile
docker build -f Dockerfile.prod -t ai-services:prod .

# Run with environment variables
docker run -p 8001:8001 --env-file .env ai-services:prod
```

## 🤝 Integration

The AI Services integrate with:

1. **Backend API** - User management, conversations, domains
2. **Frontend** - Real-time chat interface
3. **Infrastructure** - Docker, Nginx, monitoring
4. **External Services** - Ollama, Qdrant, PostgreSQL

## 📚 Documentation

- [API Documentation](http://localhost:8001/docs) - Interactive API docs
- [ReDoc](http://localhost:8001/redoc) - Alternative API docs
- [Health Check](http://localhost:8001/health) - Service status

## 🐛 Troubleshooting

### Common Issues

1. **Model Loading Failures**
   - Check internet connection for model downloads
   - Verify sufficient disk space
   - Check model compatibility

2. **Vector Database Connection**
   - Ensure Qdrant is running
   - Check host/port configuration
   - Verify network connectivity

3. **Document Processing Errors**
   - Install required libraries (PyPDF2, python-docx, openpyxl)
   - Check file format support
   - Verify file permissions

4. **RAG Processing Issues**
   - Ensure Ollama is running
   - Check model availability
   - Verify vector database has data

### Logs
Check logs for detailed error information:
```bash
# View service logs
docker logs ai-services

# Check application logs
tail -f logs/ai-services.log
```

## 🤝 Contributing

1. Follow the existing code structure
2. Add comprehensive tests for new features
3. Update documentation
4. Ensure all tests pass before submitting

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details. 