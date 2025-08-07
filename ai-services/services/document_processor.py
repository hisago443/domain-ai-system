"""
Document Processor Service
Handles multi-format document processing and text extraction
"""

import asyncio
import logging
import time
import os
from typing import List, Optional, Dict, Any
from uuid import UUID
import re

# Document processing libraries
try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    logging.warning("PyPDF2 not available - PDF processing disabled")

try:
    import docx
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False
    logging.warning("python-docx not available - DOCX processing disabled")

try:
    import openpyxl
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False
    logging.warning("openpyxl not available - Excel processing disabled")

from sqlalchemy.orm import Session
from langchain.text_splitter import RecursiveCharacterTextSplitter

from database import get_db
from models import DocumentChunk, Document as DocumentModel
from schemas import DocumentProcessResponse
from services.embedding_service import EmbeddingService

logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Service for processing documents and extracting text content"""
    
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
    
    async def process_document(
        self,
        file_path: str,
        file_type: str,
        domain_id: Optional[UUID] = None,
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ) -> DocumentProcessResponse:
        """Process a document and extract text content"""
        start_time = time.time()
        
        try:
            # Extract text based on file type
            text_content = await self._extract_text(file_path, file_type)
            
            # Clean and preprocess text
            cleaned_text = self._clean_text(text_content)
            
            # Split into chunks
            chunks = await self.extract_chunks(
                text=cleaned_text,
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap
            )
            
            # Generate embeddings for chunks
            chunk_embeddings = await self._generate_chunk_embeddings(chunks)
            
            # Save document and chunks to database
            document_id = await self._save_document_and_chunks(
                text_content=cleaned_text,
                chunks=chunks,
                chunk_embeddings=chunk_embeddings,
                file_path=file_path,
                file_type=file_type,
                domain_id=domain_id
            )
            
            processing_time = time.time() - start_time
            word_count = len(cleaned_text.split())
            
            return DocumentProcessResponse(
                text_content=cleaned_text,
                chunks=chunks,
                metadata={
                    "file_path": file_path,
                    "file_type": file_type,
                    "domain_id": str(domain_id) if domain_id else None,
                    "document_id": str(document_id),
                    "chunk_size": chunk_size,
                    "chunk_overlap": chunk_overlap
                },
                processing_time=processing_time,
                word_count=word_count,
                chunk_count=len(chunks)
            )
            
        except Exception as e:
            logger.error(f"Error processing document: {e}")
            raise
    
    async def _extract_text(self, file_path: str, file_type: str) -> str:
        """Extract text from document based on file type"""
        try:
            if file_type == "application/pdf" or file_path.lower().endswith('.pdf'):
                return await self._extract_pdf_text(file_path)
            elif file_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document" or file_path.lower().endswith('.docx'):
                return await self._extract_docx_text(file_path)
            elif file_type == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" or file_path.lower().endswith('.xlsx'):
                return await self._extract_excel_text(file_path)
            elif file_type == "text/plain" or file_path.lower().endswith('.txt'):
                return await self._extract_txt_text(file_path)
            else:
                # Try to extract as text file
                return await self._extract_txt_text(file_path)
                
        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {e}")
            raise
    
    async def _extract_pdf_text(self, file_path: str) -> str:
        """Extract text from PDF file"""
        if not PDF_AVAILABLE:
            raise ImportError("PyPDF2 not available for PDF processing")
        
        try:
            text_content = []
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text_content.append(page.extract_text())
            
            return "\n".join(text_content)
            
        except Exception as e:
            logger.error(f"Error extracting PDF text: {e}")
            raise
    
    async def _extract_docx_text(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        if not DOCX_AVAILABLE:
            raise ImportError("python-docx not available for DOCX processing")
        
        try:
            doc = docx.Document(file_path)
            text_content = []
            
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_content.append(paragraph.text)
            
            return "\n".join(text_content)
            
        except Exception as e:
            logger.error(f"Error extracting DOCX text: {e}")
            raise
    
    async def _extract_excel_text(self, file_path: str) -> str:
        """Extract text from Excel file"""
        if not EXCEL_AVAILABLE:
            raise ImportError("openpyxl not available for Excel processing")
        
        try:
            workbook = openpyxl.load_workbook(file_path, data_only=True)
            text_content = []
            
            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                text_content.append(f"Sheet: {sheet_name}")
                
                for row in sheet.iter_rows(values_only=True):
                    row_text = []
                    for cell_value in row:
                        if cell_value is not None:
                            row_text.append(str(cell_value))
                    
                    if row_text:
                        text_content.append(" | ".join(row_text))
                
                text_content.append("")  # Empty line between sheets
            
            return "\n".join(text_content)
            
        except Exception as e:
            logger.error(f"Error extracting Excel text: {e}")
            raise
    
    async def _extract_txt_text(self, file_path: str) -> str:
        """Extract text from plain text file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            # Try with different encoding
            try:
                with open(file_path, 'r', encoding='latin-1') as file:
                    return file.read()
            except Exception as e:
                logger.error(f"Error reading text file: {e}")
                raise
        except Exception as e:
            logger.error(f"Error extracting text file: {e}")
            raise
    
    def _clean_text(self, text: str) -> str:
        """Clean and preprocess extracted text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)\[\]\{\}]', '', text)
        
        # Normalize line breaks
        text = re.sub(r'\n+', '\n', text)
        
        # Remove empty lines
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        return '\n'.join(lines)
    
    async def extract_chunks(
        self,
        text: str,
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ) -> List[str]:
        """Extract text chunks using LangChain text splitter"""
        try:
            # Update text splitter parameters
            self.text_splitter.chunk_size = chunk_size
            self.text_splitter.chunk_overlap = chunk_overlap
            
            # Split text into chunks
            chunks = self.text_splitter.split_text(text)
            
            logger.info(f"Extracted {len(chunks)} chunks from text")
            return chunks
            
        except Exception as e:
            logger.error(f"Error extracting chunks: {e}")
            raise
    
    async def _generate_chunk_embeddings(self, chunks: List[str]) -> List[List[float]]:
        """Generate embeddings for text chunks"""
        try:
            embeddings = await self.embedding_service.generate_batch_embeddings(chunks)
            logger.info(f"Generated embeddings for {len(embeddings)} chunks")
            return embeddings
            
        except Exception as e:
            logger.error(f"Error generating chunk embeddings: {e}")
            # Return empty embeddings if generation fails
            return [[] for _ in chunks]
    
    async def _save_document_and_chunks(
        self,
        text_content: str,
        chunks: List[str],
        chunk_embeddings: List[List[float]],
        file_path: str,
        file_type: str,
        domain_id: Optional[UUID] = None
    ) -> UUID:
        """Save document and chunks to database"""
        try:
            db = next(get_db())
            
            # Create document record
            document = DocumentModel(
                title=os.path.basename(file_path),
                content=text_content,
                file_path=file_path,
                file_type=file_type,
                domain_id=domain_id,
                status="processed",
                metadata={
                    "chunk_count": len(chunks),
                    "word_count": len(text_content.split()),
                    "file_size": os.path.getsize(file_path) if os.path.exists(file_path) else 0
                }
            )
            
            db.add(document)
            db.commit()
            db.refresh(document)
            
            # Create chunk records
            for i, (chunk_text, embedding) in enumerate(zip(chunks, chunk_embeddings)):
                chunk = DocumentChunk(
                    document_id=document.id,
                    chunk_text=chunk_text,
                    chunk_index=i,
                    embedding_vector=embedding if embedding else None,
                    metadata={
                        "chunk_size": len(chunk_text),
                        "word_count": len(chunk_text.split())
                    }
                )
                db.add(chunk)
            
            db.commit()
            logger.info(f"Saved document and {len(chunks)} chunks to database")
            
            return document.id
            
        except Exception as e:
            logger.error(f"Error saving document and chunks: {e}")
            raise
        finally:
            db.close()
    
    async def get_document_chunks(self, document_id: UUID) -> List[Dict[str, Any]]:
        """Get chunks for a specific document"""
        try:
            db = next(get_db())
            
            chunks = db.query(DocumentChunk).filter(
                DocumentChunk.document_id == document_id
            ).order_by(DocumentChunk.chunk_index).all()
            
            return [
                {
                    "id": str(chunk.id),
                    "chunk_index": chunk.chunk_index,
                    "text": chunk.chunk_text,
                    "embedding_vector": chunk.embedding_vector,
                    "metadata": chunk.metadata
                }
                for chunk in chunks
            ]
            
        except Exception as e:
            logger.error(f"Error getting document chunks: {e}")
            return []
        finally:
            db.close()
    
    async def get_supported_formats(self) -> List[Dict[str, Any]]:
        """Get list of supported document formats"""
        return [
            {
                "format": "PDF",
                "mime_type": "application/pdf",
                "extensions": [".pdf"],
                "available": PDF_AVAILABLE
            },
            {
                "format": "DOCX",
                "mime_type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                "extensions": [".docx"],
                "available": DOCX_AVAILABLE
            },
            {
                "format": "Excel",
                "mime_type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                "extensions": [".xlsx", ".xls"],
                "available": EXCEL_AVAILABLE
            },
            {
                "format": "Text",
                "mime_type": "text/plain",
                "extensions": [".txt", ".md"],
                "available": True
            }
        ]
    
    async def get_processing_statistics(self, domain_id: Optional[UUID] = None) -> Dict[str, Any]:
        """Get document processing statistics"""
        try:
            db = next(get_db())
            
            query = db.query(DocumentModel)
            if domain_id:
                query = query.filter(DocumentModel.domain_id == domain_id)
            
            total_documents = query.count()
            total_chunks = db.query(DocumentChunk).join(DocumentModel)
            
            if domain_id:
                total_chunks = total_chunks.filter(DocumentModel.domain_id == domain_id)
            
            total_chunks = total_chunks.count()
            
            return {
                "total_documents": total_documents,
                "total_chunks": total_chunks,
                "average_chunks_per_document": total_chunks / total_documents if total_documents > 0 else 0,
                "domain_id": str(domain_id) if domain_id else None
            }
            
        except Exception as e:
            logger.error(f"Error getting processing statistics: {e}")
            return {}
        finally:
            db.close() 