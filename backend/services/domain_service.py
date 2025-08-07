from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
import uuid

from models import Domain
from schemas import DomainCreate, DomainResponse, DomainUpdate

class DomainService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_domains(self) -> List[DomainResponse]:
        """Get all active domains"""
        domains = self.db.query(Domain).filter(Domain.is_active == True).all()
        return [DomainResponse.from_orm(domain) for domain in domains]
    
    def get_domain_by_id(self, domain_id: UUID) -> Optional[Domain]:
        """Get domain by ID"""
        return self.db.query(Domain).filter(Domain.id == domain_id).first()
    
    def get_domain_by_name(self, name: str) -> Optional[Domain]:
        """Get domain by name"""
        return self.db.query(Domain).filter(Domain.name == name).first()
    
    def get_domains_by_type(self, domain_type: str) -> List[DomainResponse]:
        """Get domains by type"""
        domains = self.db.query(Domain).filter(
            Domain.domain_type == domain_type,
            Domain.is_active == True
        ).all()
        return [DomainResponse.from_orm(domain) for domain in domains]
    
    def create_domain(self, domain_data: DomainCreate) -> DomainResponse:
        """Create a new domain"""
        # Check if domain name already exists
        existing_domain = self.get_domain_by_name(domain_data.name)
        if existing_domain:
            raise ValueError("Domain name already exists")
        
        # Create new domain
        db_domain = Domain(
            id=uuid.uuid4(),
            name=domain_data.name,
            description=domain_data.description,
            domain_type=domain_data.domain_type,
            config=domain_data.config,
            is_active=True
        )
        
        self.db.add(db_domain)
        self.db.commit()
        self.db.refresh(db_domain)
        
        return DomainResponse.from_orm(db_domain)
    
    def update_domain(self, domain_id: UUID, domain_data: DomainUpdate) -> DomainResponse:
        """Update a domain"""
        domain = self.get_domain_by_id(domain_id)
        if not domain:
            raise ValueError("Domain not found")
        
        # Update fields if provided
        if domain_data.name is not None:
            # Check if new name conflicts with existing domain
            existing_domain = self.get_domain_by_name(domain_data.name)
            if existing_domain and existing_domain.id != domain_id:
                raise ValueError("Domain name already exists")
            domain.name = domain_data.name
        
        if domain_data.description is not None:
            domain.description = domain_data.description
        
        if domain_data.domain_type is not None:
            domain.domain_type = domain_data.domain_type
        
        if domain_data.config is not None:
            domain.config.update(domain_data.config)
        
        if domain_data.is_active is not None:
            domain.is_active = domain_data.is_active
        
        self.db.commit()
        self.db.refresh(domain)
        
        return DomainResponse.from_orm(domain)
    
    def delete_domain(self, domain_id: UUID) -> bool:
        """Soft delete a domain (set is_active to False)"""
        domain = self.get_domain_by_id(domain_id)
        if not domain:
            raise ValueError("Domain not found")
        
        domain.is_active = False
        self.db.commit()
        
        return True
    
    def get_domain_config(self, domain_id: UUID) -> dict:
        """Get domain configuration"""
        domain = self.get_domain_by_id(domain_id)
        if not domain:
            raise ValueError("Domain not found")
        
        return domain.config
    
    def update_domain_config(self, domain_id: UUID, config: dict) -> DomainResponse:
        """Update domain configuration"""
        domain = self.get_domain_by_id(domain_id)
        if not domain:
            raise ValueError("Domain not found")
        
        domain.config.update(config)
        self.db.commit()
        self.db.refresh(domain)
        
        return DomainResponse.from_orm(domain)
    
    def get_domain_stats(self, domain_id: UUID) -> dict:
        """Get domain statistics"""
        domain = self.get_domain_by_id(domain_id)
        if not domain:
            raise ValueError("Domain not found")
        
        # Count conversations in this domain
        conversation_count = self.db.query(domain.conversations).count()
        
        # Count documents in this domain
        document_count = self.db.query(domain.documents).count()
        
        # Count processed documents
        processed_documents = self.db.query(domain.documents).filter(
            domain.documents.any(is_processed=True)
        ).count()
        
        return {
            "domain_id": str(domain_id),
            "domain_name": domain.name,
            "conversation_count": conversation_count,
            "document_count": document_count,
            "processed_documents": processed_documents,
            "processing_rate": (processed_documents / document_count * 100) if document_count > 0 else 0
        }
    
    def initialize_default_domains(self) -> List[DomainResponse]:
        """Initialize default domains if none exist"""
        existing_domains = self.db.query(Domain).count()
        if existing_domains > 0:
            return self.get_domains()
        
        default_domains = [
            {
                "name": "Legal Assistant",
                "description": "Expert legal advice and document analysis",
                "domain_type": "legal",
                "config": {
                    "embedding_model": "BAAI/bge-base-en-v1.5",
                    "llm_model": "llama3.2:1b",
                    "max_context_length": 4096,
                    "temperature": 0.7,
                    "system_prompt": "You are a legal expert assistant. Provide accurate legal advice based on the provided context."
                }
            },
            {
                "name": "Financial Advisor",
                "description": "Financial planning and investment guidance",
                "domain_type": "financial",
                "config": {
                    "embedding_model": "sentence-transformers/all-MiniLM-L12-v2",
                    "llm_model": "llama3.2:1b",
                    "max_context_length": 4096,
                    "temperature": 0.7,
                    "system_prompt": "You are a financial advisor. Provide sound financial advice based on the provided context."
                }
            },
            {
                "name": "Medical Assistant",
                "description": "Medical information and health guidance",
                "domain_type": "medical",
                "config": {
                    "embedding_model": "sentence-transformers/all-mpnet-base-v2",
                    "llm_model": "llama3.2:1b",
                    "max_context_length": 4096,
                    "temperature": 0.7,
                    "system_prompt": "You are a medical assistant. Provide evidence-based medical information based on the provided context."
                }
            },
            {
                "name": "HR Assistant",
                "description": "Human resources and workplace guidance",
                "domain_type": "hr",
                "config": {
                    "embedding_model": "all-MiniLM-L6-v2",
                    "llm_model": "llama3.2:1b",
                    "max_context_length": 4096,
                    "temperature": 0.7,
                    "system_prompt": "You are an HR assistant. Provide guidance on workplace policies and procedures based on the provided context."
                }
            },
            {
                "name": "Technical Support",
                "description": "Technical troubleshooting and support",
                "domain_type": "technical",
                "config": {
                    "embedding_model": "all-MiniLM-L6-v2",
                    "llm_model": "llama3.2:1b",
                    "max_context_length": 4096,
                    "temperature": 0.7,
                    "system_prompt": "You are a technical support specialist. Provide clear technical guidance based on the provided context."
                }
            }
        ]
        
        created_domains = []
        for domain_data in default_domains:
            domain = Domain(
                id=uuid.uuid4(),
                name=domain_data["name"],
                description=domain_data["description"],
                domain_type=domain_data["domain_type"],
                config=domain_data["config"],
                is_active=True
            )
            self.db.add(domain)
            created_domains.append(domain)
        
        self.db.commit()
        
        return [DomainResponse.from_orm(domain) for domain in created_domains] 