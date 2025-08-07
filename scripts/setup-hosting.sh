#!/bin/bash

# Domain AI System - Hosting Setup Script
# This script sets up the complete RAG application for hosting

set -e

echo "🚀 Setting up Domain AI System for hosting..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is installed
check_docker() {
    print_status "Checking Docker installation..."
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    print_success "Docker and Docker Compose are installed"
}

# Create environment file
setup_environment() {
    print_status "Setting up environment configuration..."
    
    if [ ! -f .env ]; then
        cat > .env << 'EOF'
# Domain AI System - Environment Configuration

# =============================================================================
# DATABASE CONFIGURATION
# =============================================================================
DATABASE_URL=postgresql://postgres:password@postgres:5432/domain_ai
POSTGRES_DB=domain_ai
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password

# =============================================================================
# REDIS CONFIGURATION
# =============================================================================
REDIS_URL=redis://redis:6379
REDIS_PASSWORD=your_redis_password_here

# =============================================================================
# AI SERVICES CONFIGURATION
# =============================================================================
OLLAMA_BASE_URL=http://ai-services:11434
QDRANT_URL=http://qdrant:6333
DEFAULT_MODEL=llama3.2
EMBEDDING_MODEL=all-MiniLM-L6-v2

# =============================================================================
# SECURITY CONFIGURATION
# =============================================================================
SECRET_KEY=your-super-secret-key-change-this-in-production
JWT_SECRET_KEY=your-jwt-secret-key-change-this-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# =============================================================================
# FRONTEND CONFIGURATION
# =============================================================================
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_AI_SERVICES_URL=http://localhost:8001
NEXT_PUBLIC_APP_NAME=Domain AI System

# =============================================================================
# MONITORING CONFIGURATION
# =============================================================================
PROMETHEUS_ENABLED=true
GRAFANA_ENABLED=true
GRAFANA_PASSWORD=admin

# =============================================================================
# FILE UPLOAD CONFIGURATION
# =============================================================================
MAX_FILE_SIZE=10485760  # 10MB
ALLOWED_FILE_TYPES=pdf,docx,xlsx,txt
UPLOAD_DIR=/app/uploads

# =============================================================================
# PRODUCTION SETTINGS
# =============================================================================
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO

# =============================================================================
# CORS SETTINGS
# =============================================================================
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
ALLOWED_HOSTS=localhost,127.0.0.1

# =============================================================================
# AI MODEL SETTINGS
# =============================================================================
MODEL_TEMPERATURE=0.7
MODEL_MAX_TOKENS=4096
MODEL_TOP_P=0.9
MODEL_FREQUENCY_PENALTY=0.0
MODEL_PRESENCE_PENALTY=0.0

# =============================================================================
# VECTOR DATABASE SETTINGS
# =============================================================================
VECTOR_DIMENSION=384
SIMILARITY_THRESHOLD=0.7
MAX_RESULTS=10

# =============================================================================
# VOICE CONVERSATION SETTINGS
# =============================================================================
ENABLE_VOICE=true
SPEECH_RECOGNITION_LANGUAGE=en-US
TEXT_TO_SPEECH_VOICE=en-US-Neural2-F

# =============================================================================
# BACKUP SETTINGS
# =============================================================================
BACKUP_ENABLED=true
BACKUP_RETENTION_DAYS=30
BACKUP_SCHEDULE=0 2 * * *  # Daily at 2 AM
EOF
        print_success "Created .env file"
    else
        print_warning ".env file already exists"
    fi
}

# Build and start services
start_services() {
    print_status "Building and starting services..."
    
    # Build all services
    print_status "Building Docker images..."
    docker-compose build
    
    # Start services
    print_status "Starting services..."
    docker-compose up -d
    
    print_success "Services started successfully"
}

# Wait for services to be ready
wait_for_services() {
    print_status "Waiting for services to be ready..."
    
    # Wait for PostgreSQL
    print_status "Waiting for PostgreSQL..."
    until docker-compose exec -T postgres pg_isready -U postgres; do
        sleep 2
    done
    
    # Wait for Redis
    print_status "Waiting for Redis..."
    until docker-compose exec -T redis redis-cli ping; do
        sleep 2
    done
    
    # Wait for Qdrant
    print_status "Waiting for Qdrant..."
    until curl -s http://localhost:6333/collections; do
        sleep 2
    done
    
    # Wait for Backend
    print_status "Waiting for Backend..."
    until curl -s http://localhost:8000/health; do
        sleep 2
    done
    
    # Wait for Frontend
    print_status "Waiting for Frontend..."
    until curl -s http://localhost:3000; do
        sleep 2
    done
    
    print_success "All services are ready"
}

# Initialize database
init_database() {
    print_status "Initializing database..."
    
    # Run database initialization
    docker-compose exec backend python init_db.py
    
    print_success "Database initialized"
}

# Download AI models
download_models() {
    print_status "Downloading AI models..."
    
    # Pull Llama 3.2 model
    docker-compose exec ai-services ollama pull llama3.2
    
    print_success "AI models downloaded"
}

# Show service status
show_status() {
    print_status "Checking service status..."
    docker-compose ps
    
    echo ""
    print_success "🎉 Domain AI System is now running!"
    echo ""
    echo "📱 Access your RAG application:"
    echo "   Frontend:     http://localhost:3000"
    echo "   Backend API:  http://localhost:8000"
    echo "   AI Services:  http://localhost:8001"
    echo "   Grafana:      http://localhost:3001 (admin/admin)"
    echo "   Prometheus:   http://localhost:9090"
    echo ""
    echo "📊 Health Check URLs:"
    echo "   Frontend:     http://localhost:3000/api/health"
    echo "   Backend:      http://localhost:8000/health"
    echo "   AI Services:  http://localhost:8001/health"
    echo ""
    echo "🔧 Useful commands:"
    echo "   View logs:    docker-compose logs -f"
    echo "   Stop:         docker-compose down"
    echo "   Restart:      docker-compose restart"
    echo "   Update:       docker-compose pull && docker-compose up -d"
    echo ""
}

# Production deployment
deploy_production() {
    print_status "Setting up production deployment..."
    
    # Create production environment file
    if [ ! -f .env.prod ]; then
        cp .env .env.prod
        print_warning "Please edit .env.prod with production values"
    fi
    
    # Start production services
    print_status "Starting production services..."
    docker-compose -f docker-compose.prod.yml --env-file .env.prod up -d
    
    print_success "Production deployment started"
}

# Main execution
main() {
    echo "=========================================="
    echo "Domain AI System - Hosting Setup"
    echo "=========================================="
    echo ""
    
    # Check if we're in the right directory
    if [ ! -f "docker-compose.yml" ]; then
        print_error "Please run this script from the domain-ai-system directory"
        exit 1
    fi
    
    # Check Docker
    check_docker
    
    # Setup environment
    setup_environment
    
    # Check if production flag is provided
    if [ "$1" = "--production" ]; then
        deploy_production
    else
        # Development setup
        start_services
        wait_for_services
        init_database
        download_models
        show_status
    fi
}

# Run main function
main "$@" 