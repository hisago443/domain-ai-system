from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
import uuid
import os
from datetime import datetime

from models import Document, Domain
from schemas import DocumentCreate, DocumentResponse, DocumentUpdate

class DocumentService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_domain_documents(self, domain_id: UUID) -> List[DocumentResponse]:
        """Get all documents for a specific domain"""
        documents = self.db.query(Document).filter(
            Document.domain_id == domain_id
        ).order_by(Document.created_at.desc()).all()
        
        return [DocumentResponse.from_orm(doc) for doc in documents]
    
    def get_document_by_id(self, document_id: UUID) -> Optional[Document]:
        """Get document by ID"""
        return self.db.query(Document).filter(Document.id == document_id).first()
    
    def create_document(self, document_data: DocumentCreate, file_path: Optional[str] = None) -> DocumentResponse:
        """Create a new document"""
        # Verify domain exists and is active
        domain = self.db.query(Domain).filter(
            Domain.id == document_data.domain_id,
            Domain.is_active == True
        ).first()
        
        if not domain:
            raise ValueError("Domain not found or inactive")
        
        # Create document
        db_document = Document(
            id=uuid.uuid4(),
            domain_id=document_data.domain_id,
            title=document_data.title,
            file_path=file_path,
            file_type=document_data.file_type,
            file_size=len(document_data.content) if document_data.content else 0,
            content=document_data.content,
            is_processed=False,
            metadata=document_data.metadata
        )
        
        self.db.add(db_document)
        self.db.commit()
        self.db.refresh(db_document)
        
        return DocumentResponse.from_orm(db_document)
    
    def update_document(self, document_id: UUID, document_data: DocumentUpdate) -> DocumentResponse:
        """Update a document"""
        document = self.get_document_by_id(document_id)
        if not document:
            raise ValueError("Document not found")
        
        # Update fields if provided
        if document_data.title is not None:
            document.title = document_data.title
        
        if document_data.content is not None:
            document.content = document_data.content
            document.file_size = len(document_data.content)
        
        if document_data.metadata is not None:
            document.metadata.update(document_data.metadata)
        
        if document_data.is_processed is not None:
            document.is_processed = document_data.is_processed
            if document_data.is_processed:
                document.processed_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(document)
        
        return DocumentResponse.from_orm(document)
    
    def delete_document(self, document_id: UUID) -> bool:
        """Delete a document"""
        document = self.get_document_by_id(document_id)
        if not document:
            raise ValueError("Document not found")
        
        # Delete file if it exists
        if document.file_path and os.path.exists(document.file_path):
            try:
                os.remove(document.file_path)
            except OSError:
                pass  # File might be locked or already deleted
        
        self.db.delete(document)
        self.db.commit()
        
        return True
    
    def get_document_stats(self, domain_id: UUID) -> dict:
        """Get document statistics for a domain"""
        # Total documents
        total_documents = self.db.query(Document).filter(
            Document.domain_id == domain_id
        ).count()
        
        # Processed documents
        processed_documents = self.db.query(Document).filter(
            Document.domain_id == domain_id,
            Document.is_processed == True
        ).count()
        
        # Documents by file type
        file_type_stats = self.db.query(
            Document.file_type,
            self.db.query(Document).filter(
                Document.domain_id == domain_id,
                Document.file_type == Document.file_type
            ).count().label('count')
        ).filter(Document.domain_id == domain_id).group_by(Document.file_type).all()
        
        # Total file size
        total_size = self.db.query(Document.file_size).filter(
            Document.domain_id == domain_id
        ).all()
        total_size = sum(size[0] or 0 for size in total_size)
        
        return {
            "domain_id": str(domain_id),
            "total_documents": total_documents,
            "processed_documents": processed_documents,
            "processing_rate": (processed_documents / total_documents * 100) if total_documents > 0 else 0,
            "total_size_bytes": total_size,
            "total_size_mb": round(total_size / (1024 * 1024), 2),
            "documents_by_type": [
                {
                    "file_type": stat.file_type,
                    "count": stat.count
                }
                for stat in file_type_stats
            ]
        }
    
    def search_documents(self, domain_id: UUID, query: str, limit: int = 10) -> List[DocumentResponse]:
        """Search documents by title or content"""
        documents = self.db.query(Document).filter(
            Document.domain_id == domain_id,
            (Document.title.ilike(f"%{query}%") | Document.content.ilike(f"%{query}%"))
        ).order_by(Document.created_at.desc()).limit(limit).all()
        
        return [DocumentResponse.from_orm(doc) for doc in documents]
    
    def get_unprocessed_documents(self, domain_id: Optional[UUID] = None) -> List[DocumentResponse]:
        """Get documents that haven't been processed yet"""
        query = self.db.query(Document).filter(Document.is_processed == False)
        
        if domain_id:
            query = query.filter(Document.domain_id == domain_id)
        
        documents = query.order_by(Document.created_at.asc()).all()
        
        return [DocumentResponse.from_orm(doc) for doc in documents]
    
    def mark_document_processed(self, document_id: UUID, vector_id: Optional[str] = None) -> DocumentResponse:
        """Mark a document as processed"""
        document = self.get_document_by_id(document_id)
        if not document:
            raise ValueError("Document not found")
        
        document.is_processed = True
        document.processed_at = datetime.utcnow()
        
        if vector_id:
            document.vector_id = vector_id
        
        self.db.commit()
        self.db.refresh(document)
        
        return DocumentResponse.from_orm(document)
    
    def get_documents_by_type(self, domain_id: UUID, file_type: str) -> List[DocumentResponse]:
        """Get documents by file type"""
        documents = self.db.query(Document).filter(
            Document.domain_id == domain_id,
            Document.file_type == file_type
        ).order_by(Document.created_at.desc()).all()
        
        return [DocumentResponse.from_orm(doc) for doc in documents]
    
    def bulk_update_documents(self, document_ids: List[UUID], updates: dict) -> List[DocumentResponse]:
        """Bulk update multiple documents"""
        documents = self.db.query(Document).filter(Document.id.in_(document_ids)).all()
        
        updated_documents = []
        for document in documents:
            for key, value in updates.items():
                if hasattr(document, key):
                    setattr(document, key, value)
            
            if updates.get('is_processed'):
                document.processed_at = datetime.utcnow()
            
            updated_documents.append(document)
        
        self.db.commit()
        
        return [DocumentResponse.from_orm(doc) for doc in updated_documents]
    
    def get_document_content(self, document_id: UUID) -> Optional[str]:
        """Get document content"""
        document = self.get_document_by_id(document_id)
        if not document:
            return None
        
        return document.content
    
    def update_document_content(self, document_id: UUID, content: str) -> DocumentResponse:
        """Update document content"""
        document = self.get_document_by_id(document_id)
        if not document:
            raise ValueError("Document not found")
        
        document.content = content
        document.file_size = len(content)
        document.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(document)
        
        return DocumentResponse.from_orm(document) 