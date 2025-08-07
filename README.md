# Domain AI System

A comprehensive, 100% free/open-source domain-specific conversational AI system with switchable knowledge bases.

## 🚀 Quick Start

### Windows Users
```cmd
# Clone and setup
git clone <repository-url>
cd domain-ai-system
scripts\setup.bat
```

### Linux/Mac Users
```bash
# Clone and setup
git clone <repository-url>
cd domain-ai-system
chmod +x scripts/setup.sh
./scripts/setup.sh
```

# Access the application
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# AI Services: http://localhost:8001
# Grafana: http://localhost:3001
```

## 📊 Development Status

### ✅ Phase 1: Core Backend Foundation - COMPLETED
- Database schema and models
- Authentication system
- Basic API endpoints
- Vector database setup

### ✅ Phase 2: AI Services Integration - COMPLETED
- Embedding service with multiple models
- RAG pipeline with LangChain + Ollama
- Document processing (PDF, DOCX, Excel, text)
- Vector database operations with Qdrant
- Comprehensive RESTful API
- Full testing suite

### ✅ Phase 3: Frontend Development - COMPLETED
- Next.js 14 + TypeScript
- Real-time chat interface
- Modern UI with shadcn/ui
- User management integration
- Voice conversation features
- Text-to-speech for AI responses
- Speech-to-text for user input

### ✅ Phase 4: Integration & Deployment - COMPLETED
- End-to-end integration
- Production deployment
- Monitoring and optimization
- Voice conversation features

## 🏗️ Project Structure

```
domain-ai-system/
├── frontend/               # Next.js 14 + TypeScript + shadcn/ui
├── backend/               # FastAPI + Python + SQLAlchemy
├── ai-services/           # Ollama + LangChain integration
├── infrastructure/        # Docker, Nginx, monitoring
├── docs/                  # Documentation
├── scripts/               # Setup and deployment scripts
├── docker-compose.yml     # Development environment
├── docker-compose.prod.yml # Production environment
└── .env.example          # Environment template
```

## 🔧 Technology Stack

### Frontend
- **Next.js 14**: React framework with App Router
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first CSS framework
- **shadcn/ui**: Beautiful, accessible components

### Backend
- **FastAPI**: Modern Python web framework
- **PostgreSQL + pgvector**: Primary database with vector support
- **Redis**: Caching and session storage
- **Qdrant**: Vector database for embeddings

### AI Services
- **Ollama**: Local LLM inference
- **Llama 3.2**: Large language model
- **LangChain**: AI application framework
- **sentence-transformers**: Text embeddings
- **Qdrant**: Vector database for similarity search
- **PyPDF2**: PDF document processing
- **python-docx**: Word document processing
- **openpyxl**: Excel spreadsheet processing

### Infrastructure
- **Docker**: Containerization
- **Nginx**: Reverse proxy
- **Prometheus**: Metrics collection
- **Grafana**: Monitoring dashboards

## 🚀 Deployment

### Development Environment

The system is designed to run locally for development with Docker Compose:

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down
```

### Production Deployment

#### Option 1: Docker Compose (Recommended)

1. **Environment Setup**
   ```bash
   # Copy environment template
   cp .env.example .env.prod
   
   # Edit production environment variables
   nano .env.prod
   ```

2. **Start Production Services**
   ```bash
   # Start with production configuration
   docker-compose -f docker-compose.prod.yml --env-file .env.prod up -d
   ```

3. **Verify Deployment**
   ```bash
   # Check service status
   docker-compose -f docker-compose.prod.yml ps
   
   # View logs
   docker-compose -f docker-compose.prod.yml logs -f
   ```

#### Option 2: Kubernetes Deployment

1. **Create Namespace**
   ```yaml
   apiVersion: v1
   kind: Namespace
   metadata:
     name: domain-ai-system
   ```

2. **Apply ConfigMaps and Secrets**
   ```bash
   kubectl apply -f k8s/configmaps/
   kubectl apply -f k8s/secrets/
   ```

3. **Deploy Services**
   ```bash
   kubectl apply -f k8s/deployments/
   kubectl apply -f k8s/services/
   kubectl apply -f k8s/ingress/
   ```

#### Option 3: Cloud Platform Deployment

##### AWS ECS/Fargate
```bash
# Build and push Docker images
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
docker build -t domain-ai-frontend ./frontend
docker build -t domain-ai-backend ./backend
docker build -t domain-ai-services ./ai-services

# Deploy with ECS
aws ecs create-cluster --cluster-name domain-ai-cluster
aws ecs register-task-definition --cli-input-json file://ecs-task-definition.json
aws ecs create-service --cluster domain-ai-cluster --service-name domain-ai-service --task-definition domain-ai:1
```

##### Google Cloud Run
```bash
# Deploy to Cloud Run
gcloud run deploy domain-ai-frontend --source ./frontend --platform managed --region us-central1
gcloud run deploy domain-ai-backend --source ./backend --platform managed --region us-central1
gcloud run deploy domain-ai-services --source ./ai-services --platform managed --region us-central1
```

##### Azure Container Instances
```bash
# Deploy to Azure Container Instances
az container create --resource-group domain-ai-rg --name domain-ai-frontend --image domain-ai-frontend:latest
az container create --resource-group domain-ai-rg --name domain-ai-backend --image domain-ai-backend:latest
az container create --resource-group domain-ai-rg --name domain-ai-services --image domain-ai-services:latest
```

### Environment Variables

#### Required Variables
```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/domain_ai
REDIS_URL=redis://localhost:6379

# AI Services
OLLAMA_BASE_URL=http://localhost:11434
QDRANT_URL=http://localhost:6333

# Security
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-key

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_AI_SERVICES_URL=http://localhost:8001
```

#### Optional Variables
```bash
# Monitoring
PROMETHEUS_ENABLED=true
GRAFANA_ENABLED=true

# AI Model Configuration
DEFAULT_MODEL=llama3.2
EMBEDDING_MODEL=all-MiniLM-L6-v2

# File Upload
MAX_FILE_SIZE=10485760  # 10MB
ALLOWED_FILE_TYPES=pdf,docx,xlsx,txt
```

### SSL/TLS Configuration

#### Using Let's Encrypt with Certbot
```bash
# Install Certbot
sudo apt-get update
sudo apt-get install certbot python3-certbot-nginx

# Obtain SSL certificate
sudo certbot --nginx -d yourdomain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

#### Using Docker with SSL
```bash
# Create SSL certificates
mkdir -p ssl
openssl req -x509 -nodes -days 365 -newkey rsa:2048 -keyout ssl/nginx.key -out ssl/nginx.crt

# Update docker-compose.prod.yml to include SSL configuration
```

### Monitoring and Health Checks

#### Health Check Endpoints
- Frontend: `http://localhost:3000/api/health`
- Backend: `http://localhost:8000/health`
- AI Services: `http://localhost:8001/health`

#### Monitoring Setup
```bash
# Access Grafana dashboard
# URL: http://localhost:3001
# Default credentials: admin/admin

# View Prometheus metrics
# URL: http://localhost:9090
```

### Backup and Recovery

#### Database Backup
```bash
# PostgreSQL backup
pg_dump -h localhost -U username -d domain_ai > backup_$(date +%Y%m%d_%H%M%S).sql

# Redis backup
redis-cli BGSAVE
cp /var/lib/redis/dump.rdb backup_redis_$(date +%Y%m%d_%H%M%S).rdb
```

#### Vector Database Backup
```bash
# Qdrant backup
curl -X POST "http://localhost:6333/collections/domain_ai/snapshots/create" \
  -H "Content-Type: application/json" \
  -d '{"name": "backup_$(date +%Y%m%d_%H%M%S)"}'
```

### Scaling Considerations

#### Horizontal Scaling
```bash
# Scale backend services
docker-compose -f docker-compose.prod.yml up -d --scale backend=3 --scale ai-services=2

# Load balancer configuration
# Add nginx load balancer configuration
```

#### Resource Optimization
```bash
# Monitor resource usage
docker stats

# Optimize memory usage
# Add memory limits to docker-compose.prod.yml
```

## 📚 Documentation

See the [docs/](docs/) directory for comprehensive documentation.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

---

**100% Free and Open Source** ❤️ 