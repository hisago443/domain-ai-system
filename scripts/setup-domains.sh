#!/bin/bash

# Domain AI System - Domain Setup Script
# This script sets up domain-specific knowledge bases for medical, legal, and finance

set -e

echo "🎯 Setting up Domain-Specific Knowledge Bases..."

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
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

# Check if services are running
check_services() {
    print_status "Checking if services are running..."
    
    if ! curl -s http://localhost:8000/health > /dev/null; then
        print_warning "Backend service not running. Starting services..."
        docker-compose up -d
        sleep 10
    fi
    
    if ! curl -s http://localhost:8001/health > /dev/null; then
        print_warning "AI Services not running. Please start the application first."
        exit 1
    fi
    
    print_success "Services are running"
}

# Create medical domain
create_medical_domain() {
    print_status "Creating Medical Expert domain..."
    
    MEDICAL_RESPONSE=$(curl -s -X POST "http://localhost:8000/domains/" \
        -H "Content-Type: application/json" \
        -d '{
            "name": "Medical Expert",
            "description": "Comprehensive medical knowledge base for healthcare professionals",
            "domain_type": "medical",
            "config": {
                "specialization": "general_medicine",
                "compliance": "HIPAA",
                "language": "professional_medical",
                "confidence_threshold": 0.8
            }
        }')
    
    MEDICAL_DOMAIN_ID=$(echo $MEDICAL_RESPONSE | grep -o '"id":"[^"]*"' | cut -d'"' -f4)
    
    if [ ! -z "$MEDICAL_DOMAIN_ID" ]; then
        print_success "Medical domain created with ID: $MEDICAL_DOMAIN_ID"
        echo "MEDICAL_DOMAIN_ID=$MEDICAL_DOMAIN_ID" > .domain_ids
    else
        print_warning "Medical domain may already exist"
    fi
}

# Create legal domain
create_legal_domain() {
    print_status "Creating Legal Expert domain..."
    
    LEGAL_RESPONSE=$(curl -s -X POST "http://localhost:8000/domains/" \
        -H "Content-Type: application/json" \
        -d '{
            "name": "Legal Expert",
            "description": "Comprehensive legal knowledge base for legal professionals",
            "domain_type": "legal",
            "config": {
                "jurisdiction": "general",
                "practice_areas": ["contracts", "employment", "intellectual_property"],
                "language": "legal_technical",
                "disclaimer_required": true
            }
        }')
    
    LEGAL_DOMAIN_ID=$(echo $LEGAL_RESPONSE | grep -o '"id":"[^"]*"' | cut -d'"' -f4)
    
    if [ ! -z "$LEGAL_DOMAIN_ID" ]; then
        print_success "Legal domain created with ID: $LEGAL_DOMAIN_ID"
        echo "LEGAL_DOMAIN_ID=$LEGAL_DOMAIN_ID" >> .domain_ids
    else
        print_warning "Legal domain may already exist"
    fi
}

# Create finance domain
create_finance_domain() {
    print_status "Creating Finance Expert domain..."
    
    FINANCE_RESPONSE=$(curl -s -X POST "http://localhost:8000/domains/" \
        -H "Content-Type: application/json" \
        -d '{
            "name": "Finance Expert",
            "description": "Comprehensive financial knowledge base for investment and business",
            "domain_type": "financial",
            "config": {
                "specialization": "investment_analysis",
                "regulations": "SEC_compliance",
                "language": "financial_technical",
                "risk_disclosure": true
            }
        }')
    
    FINANCE_DOMAIN_ID=$(echo $FINANCE_RESPONSE | grep -o '"id":"[^"]*"' | cut -d'"' -f4)
    
    if [ ! -z "$FINANCE_DOMAIN_ID" ]; then
        print_success "Finance domain created with ID: $FINANCE_DOMAIN_ID"
        echo "FINANCE_DOMAIN_ID=$FINANCE_DOMAIN_ID" >> .domain_ids
    else
        print_warning "Finance domain may already exist"
    fi
}

# Create technical domain
create_technical_domain() {
    print_status "Creating Technical Expert domain..."
    
    TECHNICAL_RESPONSE=$(curl -s -X POST "http://localhost:8000/domains/" \
        -H "Content-Type: application/json" \
        -d '{
            "name": "Technical Expert",
            "description": "Comprehensive technical knowledge base for software and engineering",
            "domain_type": "technical",
            "config": {
                "specialization": "software_engineering",
                "languages": ["python", "javascript", "java", "go"],
                "frameworks": ["react", "fastapi", "spring", "django"],
                "language": "technical_technical"
            }
        }')
    
    TECHNICAL_DOMAIN_ID=$(echo $TECHNICAL_RESPONSE | grep -o '"id":"[^"]*"' | cut -d'"' -f4)
    
    if [ ! -z "$TECHNICAL_DOMAIN_ID" ]; then
        print_success "Technical domain created with ID: $TECHNICAL_DOMAIN_ID"
        echo "TECHNICAL_DOMAIN_ID=$TECHNICAL_DOMAIN_ID" >> .domain_ids
    else
        print_warning "Technical domain may already exist"
    fi
}

# Upload sample documents if they exist
upload_sample_documents() {
    print_status "Checking for sample documents..."
    
    if [ -d "sample_documents" ]; then
        print_status "Found sample documents directory"
        
        # Upload medical documents
        if [ -f "sample_documents/medical_guidelines.pdf" ]; then
            print_status "Uploading medical guidelines..."
            curl -s -X POST "http://localhost:8001/documents/process" \
                -F "file=@sample_documents/medical_guidelines.pdf" \
                -F "domain_id=$MEDICAL_DOMAIN_ID" > /dev/null
            print_success "Medical guidelines uploaded"
        fi
        
        # Upload legal documents
        if [ -f "sample_documents/contract_law.pdf" ]; then
            print_status "Uploading contract law..."
            curl -s -X POST "http://localhost:8001/documents/process" \
                -F "file=@sample_documents/contract_law.pdf" \
                -F "domain_id=$LEGAL_DOMAIN_ID" > /dev/null
            print_success "Contract law uploaded"
        fi
        
        # Upload finance documents
        if [ -f "sample_documents/investment_guide.pdf" ]; then
            print_status "Uploading investment guide..."
            curl -s -X POST "http://localhost:8001/documents/process" \
                -F "file=@sample_documents/investment_guide.pdf" \
                -F "domain_id=$FINANCE_DOMAIN_ID" > /dev/null
            print_success "Investment guide uploaded"
        fi
    else
        print_warning "No sample documents found. Create a 'sample_documents' directory with your domain-specific PDFs."
    fi
}

# Show usage instructions
show_instructions() {
    echo ""
    print_success "🎉 Domain setup complete!"
    echo ""
    echo "📱 Access your multi-domain RAG application:"
    echo "   URL: http://localhost:3000"
    echo ""
    echo "🏥 Medical Expert: Ask about symptoms, treatments, medications"
    echo "⚖️  Legal Expert: Ask about contracts, laws, legal procedures"
    echo "💰 Finance Expert: Ask about investments, ROI, financial planning"
    echo "💻 Technical Expert: Ask about programming, APIs, software design"
    echo ""
    echo "📚 To add your own documents:"
    echo "   curl -X POST 'http://localhost:8001/documents/process' \\"
    echo "     -F 'file=@your_document.pdf' \\"
    echo "     -F 'domain_id=YOUR_DOMAIN_ID'"
    echo ""
    echo "🔧 Domain IDs saved in: .domain_ids"
    echo ""
    echo "💡 Example conversations:"
    echo "   Medical: 'What are the symptoms of diabetes?'"
    echo "   Legal: 'What are the requirements for a valid contract?'"
    echo "   Finance: 'How do I calculate compound interest?'"
    echo "   Technical: 'What are the best practices for API design?'"
    echo ""
}

# Main execution
main() {
    echo "=========================================="
    echo "Domain AI System - Domain Setup"
    echo "=========================================="
    echo ""
    
    # Check if we're in the right directory
    if [ ! -f "docker-compose.yml" ]; then
        echo "Please run this script from the domain-ai-system directory"
        exit 1
    fi
    
    # Check services
    check_services
    
    # Create domains
    create_medical_domain
    create_legal_domain
    create_finance_domain
    create_technical_domain
    
    # Upload documents
    upload_sample_documents
    
    # Show instructions
    show_instructions
}

# Run main function
main "$@" 