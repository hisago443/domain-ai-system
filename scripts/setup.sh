#!/bin/bash

# =============================================================================
# DOMAIN AI SYSTEM - SETUP SCRIPT
# =============================================================================
# This script sets up the complete domain-specific AI system

set -e

echo "🚀 Setting up Domain AI System..."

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

# Check if required ports are available
check_ports() {
    print_status "Checking if required ports are available..."
    
    local ports=(3000 8000 8001 5432 6379 6333 80 9090 3001)
    
    for port in "${ports[@]}"; do
        if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
            print_warning "Port $port is already in use"
        else
            print_success "Port $port is available"
        fi
    done
}

# Create environment file
setup_env() {
    print_status "Setting up environment file..."
    
    if [ ! -f .env ]; then
        cp .env.example .env
        print_success "Created .env file from template"
        print_warning "Please edit .env file with your configuration"
    else
        print_warning ".env file already exists"
    fi
}

# Build and start services
start_services() {
    print_status "Building and starting services..."
    
    # Build images
    docker-compose build
    
    # Start services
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
    until curl -f http://localhost:6333/collections; do
        sleep 2
    done
    
    print_success "All services are ready"
}

# Initialize database
init_database() {
    print_status "Initializing database..."
    
    # Run database migrations
    docker-compose exec backend alembic upgrade head
    
    print_success "Database initialized"
}

# Setup AI models
setup_ai_models() {
    print_status "Setting up AI models..."
    
    # Pull Ollama models
    docker-compose exec ai-services ollama pull llama3.2
    
    print_success "AI models setup complete"
}

# Show service status
show_status() {
    print_status "Service Status:"
    docker-compose ps
    
    echo ""
    print_status "Access URLs:"
    echo "  Frontend: http://localhost:3000"
    echo "  Backend API: http://localhost:8000"
    echo "  AI Services: http://localhost:8001"
    echo "  Grafana: http://localhost:3001"
    echo "  Prometheus: http://localhost:9090"
    echo "  Qdrant: http://localhost:6333"
}

# Main setup function
main() {
    echo "=============================================================================="
    echo "                    DOMAIN AI SYSTEM SETUP"
    echo "=============================================================================="
    echo ""
    
    check_docker
    check_ports
    setup_env
    start_services
    wait_for_services
    init_database
    setup_ai_models
    show_status
    
    echo ""
    print_success "Setup completed successfully!"
    echo ""
    print_status "Next steps:"
    echo "  1. Edit .env file with your configuration"
    echo "  2. Access the application at http://localhost:3000"
    echo "  3. Check logs with: docker-compose logs -f"
    echo "  4. Stop services with: docker-compose down"
}

# Run main function
main "$@" 