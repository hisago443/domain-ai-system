# Domain AI System - Backend

A FastAPI-based backend for the Domain AI System, providing RESTful APIs for domain-specific conversational AI with RAG capabilities.

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 16+ with pgvector extension
- Redis 7+
- Docker (optional, for containerized deployment)

### Installation

1. **Clone and navigate to backend directory:**
```bash
cd domain-ai-system/backend
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables:**
```bash
cp .env.example .env
# Edit .env with your database credentials
```

5. **Initialize database:**
```bash
python init_db.py
```

6. **Start the server:**
```bash
python main.py
```

The API will be available at `http://localhost:8000`

## 📚 API Documentation

Once the server is running, you can access:

- **Interactive API Docs (Swagger):** http://localhost:8000/docs
- **ReDoc Documentation:** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/health

## 🏗️ Architecture

### Core Components

1. **Database Layer**
   - PostgreSQL with pgvector for vector storage
   - SQLAlchemy ORM for database operations
   - Alembic for database migrations

2. **Authentication System**
   - JWT-based authentication
   - Role-based access control (admin, domain_expert, standard, guest)
   - Password hashing with bcrypt

3. **Domain Management**
   - Multi-domain support (Legal, Financial, Medical, HR, Technical)
   - Domain-specific configurations
   - Vector database collections per domain

4. **Conversation System**
   - Real-time chat sessions
   - Message history and threading
   - Conversation metadata and search

5. **Document Processing**
   - Multi-format document support (PDF, DOCX, TXT, HTML, MD)
   - Document chunking and vectorization
   - Processing pipeline with status tracking

### Database Schema

```
users
├── id (UUID, PK)
├── email (String, Unique)
├── username (String, Unique)
├── hashed_password (String)
├── role (String)
├── is_active (Boolean)
├── preferences (JSON)
└── created_at, updated_at (DateTime)

domains
├── id (UUID, PK)
├── name (String, Unique)
├── description (Text)
├── domain_type (String)
├── config (JSON)
├── is_active (Boolean)
└── created_at, updated_at (DateTime)

conversations
├── id (UUID, PK)
├── user_id (UUID, FK)
├── domain_id (UUID, FK)
├── title (String)
├── is_active (Boolean)
├── metadata (JSON)
└── created_at, updated_at (DateTime)

messages
├── id (UUID, PK)
├── conversation_id (UUID, FK)
├── content (Text)
├── role (String)
├── metadata (JSON)
└── created_at (DateTime)

documents
├── id (UUID, PK)
├── domain_id (UUID, FK)
├── title (String)
├── content (Text)
├── file_path (String)
├── file_type (String)
├── file_size (Integer)
├── vector_id (String)
├── processed_at (DateTime)
├── is_processed (Boolean)
├── metadata (JSON)
└── created_at, updated_at (DateTime)
```

## 🔧 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user info

### Domains
- `GET /api/domains` - Get all domains
- `POST /api/domains` - Create domain (admin only)
- `GET /api/domains/{domain_id}` - Get specific domain
- `PUT /api/domains/{domain_id}` - Update domain
- `DELETE /api/domains/{domain_id}` - Delete domain

### Conversations
- `GET /api/conversations` - Get user conversations
- `POST /api/conversations` - Create conversation
- `GET /api/conversations/{conversation_id}` - Get conversation
- `PUT /api/conversations/{conversation_id}` - Update conversation
- `DELETE /api/conversations/{conversation_id}` - Archive conversation

### Messages
- `POST /api/conversations/{conversation_id}/messages` - Send message
- `GET /api/conversations/{conversation_id}/messages` - Get messages

### Documents
- `GET /api/documents/{domain_id}` - Get domain documents
- `POST /api/documents` - Upload document
- `GET /api/documents/{document_id}` - Get document
- `PUT /api/documents/{document_id}` - Update document
- `DELETE /api/documents/{document_id}` - Delete document

## 🔐 Security

### Authentication
- JWT tokens with configurable expiration
- Secure password hashing with bcrypt
- Role-based access control

### Authorization
- **Admin**: Full system access
- **Domain Expert**: Domain-specific document management
- **Standard**: Basic chat and document access
- **Guest**: Read-only access

### Data Protection
- Input validation with Pydantic
- SQL injection prevention with SQLAlchemy
- XSS protection with proper content encoding

## 🧪 Testing

### Run Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=.

# Run specific test file
pytest test_auth.py
```

### Test Backend Foundation
```bash
python test_backend.py
```

## 🐳 Docker Deployment

### Development
```bash
docker-compose up backend
```

### Production
```bash
docker-compose -f docker-compose.prod.yml up backend
```

## 📊 Monitoring

### Health Checks
- Database connectivity
- Redis connectivity
- Service status

### Metrics
- Request/response times
- Error rates
- Database query performance
- Memory usage

## 🔄 Development Workflow

1. **Feature Development**
   ```bash
   # Create feature branch
   git checkout -b feature/new-feature
   
   # Make changes and test
   python test_backend.py
   pytest
   
   # Commit changes
   git add .
   git commit -m "Add new feature"
   ```

2. **Database Migrations**
   ```bash
   # Create migration
   alembic revision --autogenerate -m "Description"
   
   # Apply migration
   alembic upgrade head
   ```

3. **Code Quality**
   ```bash
   # Format code
   black .
   isort .
   
   # Lint code
   flake8 .
   mypy .
   ```

## 🚨 Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Check PostgreSQL is running
   - Verify connection string in `.env`
   - Ensure pgvector extension is installed

2. **Import Errors**
   - Verify virtual environment is activated
   - Check all dependencies are installed
   - Ensure Python path includes backend directory

3. **Authentication Issues**
   - Verify JWT secret key is set
   - Check token expiration settings
   - Ensure password meets complexity requirements

### Logs
- Application logs: Check console output
- Database logs: Check PostgreSQL logs
- Error tracking: Structured logging with structlog

## 📝 Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/domain_ai

# Redis
REDIS_URL=redis://localhost:6379

# Security
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30

# AI Services
OLLAMA_URL=http://localhost:11434
QDRANT_URL=http://localhost:6333

# Environment
ENVIRONMENT=development
DEBUG=true
```

## 🤝 Contributing

1. Follow the existing code style
2. Add tests for new features
3. Update documentation
4. Ensure all tests pass
5. Submit pull request with detailed description

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details. 