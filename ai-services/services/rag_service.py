"""
RAG Service
Handles Retrieval-Augmented Generation using LangChain and Ollama
"""

import asyncio
import logging
import time
from typing import List, Optional, Dict, Any
from uuid import UUID
import os
import httpx

from langchain.llms import Ollama
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import Qdrant
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db
from models import RAGSession, Domain, Document as DocumentModel
from schemas import RAGRequest, RAGResponse
from services.embedding_service import EmbeddingService
from services.vector_service import VectorService

logger = logging.getLogger(__name__)

class RAGService:
    """Service for Retrieval-Augmented Generation"""
    
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_service = VectorService()
        self.llm = None
        self.embeddings = None
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize LLM and embedding models"""
        try:
            # Initialize Ollama LLM
            self.llm = Ollama(
                model="llama3.2:1b",
                base_url="http://localhost:11434",
                temperature=0.7
            )
            logger.info("Initialized Ollama LLM")
            
            # Initialize embeddings
            self.embeddings = HuggingFaceEmbeddings(
                model_name="BAAI/bge-base-en-v1.5"
            )
            logger.info("Initialized embedding model")
            
        except Exception as e:
            logger.error(f"Error initializing models: {e}")
            # Fallback to mock models for testing
            self.llm = None
            self.embeddings = None
    
    async def process_query(
        self,
        query: str,
        domain_id: Optional[UUID] = None,
        max_results: int = 5,
        temperature: float = 0.7
    ) -> RAGResponse:
        """Process a RAG query with context retrieval and LLM response"""
        start_time = time.time()
        
        try:
            # Get domain configuration
            domain_config = await self._get_domain_config(domain_id)
            
            # Retrieve relevant context
            context_sources = await self._retrieve_context(
                query=query,
                domain_id=domain_id,
                max_results=max_results
            )
            
            # Generate response using LLM
            response = await self._generate_response(
                query=query,
                context_sources=context_sources,
                domain_config=domain_config,
                temperature=temperature
            )
            
            # Calculate confidence score
            confidence_score = self._calculate_confidence(context_sources)
            
            # Save RAG session
            await self._save_rag_session(
                query=query,
                response=response,
                domain_id=domain_id,
                context_sources=context_sources
            )
            
            processing_time = time.time() - start_time
            
            return RAGResponse(
                response=response,
                context_sources=context_sources,
                confidence_score=confidence_score,
                processing_time=processing_time,
                metadata={
                    "domain_id": str(domain_id) if domain_id else None,
                    "max_results": max_results,
                    "temperature": temperature
                }
            )
            
        except Exception as e:
            logger.error(f"Error processing RAG query: {e}")
            raise
    
    async def process_chat(
        self,
        message: str,
        domain_id: Optional[UUID] = None,
        conversation_id: Optional[UUID] = None,
        max_results: int = 5,
        temperature: float = 0.7
    ) -> RAGResponse:
        """Process a chat message with conversation context"""
        start_time = time.time()
        
        try:
            # Get conversation history if available
            conversation_history = await self._get_conversation_history(conversation_id)
            
            # Combine message with history for better context
            enhanced_query = self._enhance_query_with_history(message, conversation_history)
            
            # Process as regular query
            response = await self.process_query(
                query=enhanced_query,
                domain_id=domain_id,
                max_results=max_results,
                temperature=temperature
            )
            
            # Update response metadata
            response.metadata.update({
                "conversation_id": str(conversation_id) if conversation_id else None,
                "message_type": "chat"
            })
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing chat: {e}")
            raise
    
    async def _get_domain_config(self, domain_id: Optional[UUID]) -> Dict[str, Any]:
        """Get domain configuration for RAG processing"""
        try:
            if not domain_id:
                return self._get_default_config()
            
            db = next(get_db())
            domain = db.query(Domain).filter(Domain.id == domain_id).first()
            
            if domain and domain.config:
                return domain.config
            else:
                return self._get_default_config()
                
        except Exception as e:
            logger.error(f"Error getting domain config: {e}")
            return self._get_default_config()
        finally:
            db.close()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default RAG configuration"""
        return {
            "embedding_model": "BAAI/bge-base-en-v1.5",
            "llm_model": "llama3.2:1b",
            "max_context_length": 4096,
            "temperature": 0.7,
            "system_prompt": "You are a helpful AI assistant. Provide accurate and helpful responses based on the provided context."
        }
    
    async def _retrieve_context(
        self,
        query: str,
        domain_id: Optional[UUID] = None,
        max_results: int = 5
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant context from vector database"""
        try:
            # Generate query embedding
            query_embedding = await self.embedding_service.generate_embedding(query)
            
            # Search vector database
            search_results = await self.vector_service.search_vectors(
                query_vector=query_embedding,
                collection_name=f"domain_{domain_id}" if domain_id else "general",
                top_k=max_results,
                score_threshold=0.5
            )
            
            # Format results
            context_sources = []
            for result in search_results:
                context_sources.append({
                    "text": result.get("text", ""),
                    "source": result.get("source", ""),
                    "score": result.get("score", 0.0),
                    "metadata": result.get("metadata", {})
                })
            
            return context_sources
            
        except Exception as e:
            logger.error(f"Error retrieving context: {e}")
            return []
    
    async def _generate_response(
        self,
        query: str,
        context_sources: List[Dict[str, Any]],
        domain_config: Dict[str, Any],
        temperature: float = 0.7
    ) -> str:
        """Generate response using LLM with retrieved context"""
        try:
            if not self.llm:
                # Fallback response if LLM not available
                return self._generate_fallback_response(query, context_sources)
            
            # Prepare context
            context_text = self._prepare_context_text(context_sources)
            
            # Create prompt template
            prompt_template = PromptTemplate(
                input_variables=["context", "question"],
                template=domain_config.get("system_prompt", "") + "\n\nContext: {context}\n\nQuestion: {question}\n\nAnswer:"
            )
            
            # Generate response
            prompt = prompt_template.format(
                context=context_text,
                question=query
            )
            
            response = self.llm(prompt)
            
            return response.strip()
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return self._generate_fallback_response(query, context_sources)
    
    def _prepare_context_text(self, context_sources: List[Dict[str, Any]]) -> str:
        """Prepare context text from retrieved sources"""
        if not context_sources:
            return "No relevant context found."
        
        context_parts = []
        for i, source in enumerate(context_sources, 1):
            text = source.get("text", "")
            score = source.get("score", 0.0)
            context_parts.append(f"Source {i} (relevance: {score:.2f}): {text}")
        
        return "\n\n".join(context_parts)
    
    def _generate_fallback_response(
        self,
        query: str,
        context_sources: List[Dict[str, Any]]
    ) -> str:
        """Generate fallback response when LLM is not available"""
        if context_sources:
            best_source = max(context_sources, key=lambda x: x.get("score", 0.0))
            return f"Based on the available information: {best_source.get('text', 'No specific information found.')}"
        else:
            return "I don't have enough information to provide a specific answer to your question."
    
    def _calculate_confidence(self, context_sources: List[Dict[str, Any]]) -> float:
        """Calculate confidence score based on context quality"""
        if not context_sources:
            return 0.0
        
        # Calculate average similarity score
        scores = [source.get("score", 0.0) for source in context_sources]
        avg_score = sum(scores) / len(scores)
        
        # Normalize to 0-1 range
        confidence = min(avg_score, 1.0)
        
        return confidence
    
    async def _save_rag_session(
        self,
        query: str,
        response: str,
        domain_id: Optional[UUID] = None,
        context_sources: List[Dict[str, Any]] = None
    ):
        """Save RAG session to database"""
        try:
            db = next(get_db())
            
            rag_session = RAGSession(
                conversation_id=None,  # Will be set when conversation is available
                domain_id=domain_id,
                query=query,
                response=response,
                context_sources=context_sources or []
            )
            
            db.add(rag_session)
            db.commit()
            
            logger.info(f"Saved RAG session with ID: {rag_session.id}")
            
        except Exception as e:
            logger.error(f"Error saving RAG session: {e}")
        finally:
            db.close()
    
    async def _get_conversation_history(self, conversation_id: Optional[UUID]) -> List[str]:
        """Get conversation history for context enhancement"""
        if not conversation_id:
            return []
        
        try:
            db = next(get_db())
            # This would query the messages table for conversation history
            # For now, return empty list
            return []
        except Exception as e:
            logger.error(f"Error getting conversation history: {e}")
            return []
        finally:
            db.close()
    
    def _enhance_query_with_history(self, message: str, history: List[str]) -> str:
        """Enhance query with conversation history"""
        if not history:
            return message
        
        # Combine recent history with current message
        recent_history = history[-3:]  # Last 3 messages
        enhanced_query = f"Previous context: {' '.join(recent_history)}\n\nCurrent question: {message}"
        
        return enhanced_query
    
    async def get_rag_statistics(self, domain_id: Optional[UUID] = None) -> Dict[str, Any]:
        """Get RAG usage statistics"""
        try:
            db = next(get_db())
            
            query = db.query(RAGSession)
            if domain_id:
                query = query.filter(RAGSession.domain_id == domain_id)
            
            total_sessions = query.count()
            avg_processing_time = db.query(func.avg(RAGSession.processing_time)).scalar() or 0.0
            
            return {
                "total_sessions": total_sessions,
                "average_processing_time": float(avg_processing_time),
                "domain_id": str(domain_id) if domain_id else None
            }
            
        except Exception as e:
            logger.error(f"Error getting RAG statistics: {e}")
            return {}
        finally:
            db.close() 