#!/bin/bash

# Domain AI System - Frontend Fix Script
# This script fixes common frontend compilation issues

set -e

echo "🔧 Fixing Frontend Compilation Issues..."

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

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

# Check if we're in the right directory
check_directory() {
    if [ ! -f "docker-compose.yml" ]; then
        print_error "Please run this script from the domain-ai-system directory"
        exit 1
    fi
}

# Install missing dependencies
install_dependencies() {
    print_status "Installing missing dependencies..."
    
    cd frontend
    
    # Install dependencies
    npm install
    
    # Install specific missing packages
    npm install @tanstack/react-query@^5.0.0 next-themes@^0.2.0
    
    print_success "Dependencies installed"
    
    cd ..
}

# Clear Next.js cache
clear_cache() {
    print_status "Clearing Next.js cache..."
    
    cd frontend
    
    # Remove .next directory
    rm -rf .next
    
    # Clear node_modules and reinstall if needed
    if [ "$1" = "--clean" ]; then
        print_status "Performing clean install..."
        rm -rf node_modules package-lock.json
        npm install
    fi
    
    cd ..
    
    print_success "Cache cleared"
}

# Rebuild frontend container
rebuild_frontend() {
    print_status "Rebuilding frontend container..."
    
    # Stop frontend container
    docker-compose stop frontend
    
    # Remove frontend container
    docker-compose rm -f frontend
    
    # Rebuild frontend
    docker-compose build frontend
    
    # Start frontend
    docker-compose up -d frontend
    
    print_success "Frontend container rebuilt"
}

# Check frontend health
check_frontend() {
    print_status "Checking frontend health..."
    
    # Wait for frontend to start
    sleep 10
    
    # Check if frontend is responding
    if curl -s http://localhost:3000 > /dev/null; then
        print_success "Frontend is running at http://localhost:3000"
    else
        print_warning "Frontend may still be starting up..."
        print_status "Check logs with: docker-compose logs frontend"
    fi
}

# Show logs
show_logs() {
    print_status "Frontend logs:"
    docker-compose logs frontend --tail=50
}

# Main execution
main() {
    echo "=========================================="
    echo "Frontend Fix Script"
    echo "=========================================="
    echo ""
    
    # Check directory
    check_directory
    
    # Install dependencies
    install_dependencies
    
    # Clear cache
    clear_cache
    
    # Rebuild frontend
    rebuild_frontend
    
    # Check frontend
    check_frontend
    
    echo ""
    print_success "🎉 Frontend fix complete!"
    echo ""
    echo "📱 Access your application:"
    echo "   Frontend: http://localhost:3000"
    echo "   Backend:  http://localhost:8000"
    echo "   AI Services: http://localhost:8001"
    echo ""
    echo "🔧 If issues persist:"
    echo "   - Check logs: docker-compose logs frontend"
    echo "   - Restart all: docker-compose restart"
    echo "   - Clean install: ./scripts/fix-frontend.sh --clean"
    echo ""
}

# Check for clean flag
if [ "$1" = "--clean" ]; then
    clear_cache --clean
fi

# Run main function
main "$@" 