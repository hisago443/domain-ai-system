"""
Embedding Service
Handles text embedding generation using sentence-transformers
"""

import asyncio
import logging
from typing import List, Optional, Dict, Any
import numpy as np
from sentence_transformers import SentenceTransformer
import os
import torch
from sqlalchemy.orm import Session
from uuid import UUID

from database import get_db
from models import Embedding
from schemas import EmbeddingRequest, EmbeddingResponse

logger = logging.getLogger(__name__)

class EmbeddingService:
    """Service for generating and managing text embeddings"""
    
    def __init__(self):
        self.models = {}
        self.default_model = "BAAI/bge-base-en-v1.5"
        self._load_models()
    
    def _load_models(self):
        """Load embedding models into memory"""
        try:
            # Load default model
            self.models[self.default_model] = SentenceTransformer(self.default_model)
            logger.info(f"Loaded embedding model: {self.default_model}")
            
            # Load additional models if specified
            additional_models = [
                "sentence-transformers/all-MiniLM-L6-v2",
                "sentence-transformers/all-mpnet-base-v2"
            ]
            
            for model_name in additional_models:
                try:
                    self.models[model_name] = SentenceTransformer(model_name)
                    logger.info(f"Loaded embedding model: {model_name}")
                except Exception as e:
                    logger.warning(f"Failed to load model {model_name}: {e}")
                    
        except Exception as e:
            logger.error(f"Error loading embedding models: {e}")
            raise
    
    async def generate_embedding(
        self, 
        text: str, 
        model_name: str = "BAAI/bge-base-en-v1.5"
    ) -> List[float]:
        """Generate embedding for a single text"""
        try:
            if model_name not in self.models:
                # Load model if not already loaded
                self.models[model_name] = SentenceTransformer(model_name)
                logger.info(f"Loaded new embedding model: {model_name}")
            
            # Generate embedding
            embedding = self.models[model_name].encode(text)
            
            # Convert to list of floats
            embedding_list = embedding.tolist()
            
            logger.info(f"Generated embedding with {len(embedding_list)} dimensions")
            return embedding_list
            
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise
    
    async def generate_batch_embeddings(
        self, 
        texts: List[str], 
        model_name: str = "BAAI/bge-base-en-v1.5"
    ) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        try:
            if model_name not in self.models:
                # Load model if not already loaded
                self.models[model_name] = SentenceTransformer(model_name)
                logger.info(f"Loaded new embedding model: {model_name}")
            
            # Generate embeddings in batch
            embeddings = self.models[model_name].encode(texts)
            
            # Convert to list of lists
            embeddings_list = embeddings.tolist()
            
            logger.info(f"Generated {len(embeddings_list)} embeddings with {len(embeddings_list[0])} dimensions each")
            return embeddings_list
            
        except Exception as e:
            logger.error(f"Error generating batch embeddings: {e}")
            raise
    
    async def save_embedding(
        self,
        text: str,
        embedding_vector: List[float],
        model_name: str,
        domain_id: Optional[UUID] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Embedding:
        """Save embedding to database"""
        try:
            db = next(get_db())
            
            embedding = Embedding(
                text=text,
                embedding_vector=embedding_vector,
                model_name=model_name,
                domain_id=domain_id,
                metadata=metadata or {}
            )
            
            db.add(embedding)
            db.commit()
            db.refresh(embedding)
            
            logger.info(f"Saved embedding with ID: {embedding.id}")
            return embedding
            
        except Exception as e:
            logger.error(f"Error saving embedding: {e}")
            raise
        finally:
            db.close()
    
    async def get_embedding_by_id(self, embedding_id: UUID) -> Optional[Embedding]:
        """Get embedding by ID"""
        try:
            db = next(get_db())
            embedding = db.query(Embedding).filter(Embedding.id == embedding_id).first()
            return embedding
        except Exception as e:
            logger.error(f"Error getting embedding: {e}")
            raise
        finally:
            db.close()
    
    async def get_embeddings_by_domain(
        self, 
        domain_id: UUID, 
        model_name: Optional[str] = None,
        limit: int = 100
    ) -> List[Embedding]:
        """Get embeddings for a specific domain"""
        try:
            db = next(get_db())
            query = db.query(Embedding).filter(Embedding.domain_id == domain_id)
            
            if model_name:
                query = query.filter(Embedding.model_name == model_name)
            
            embeddings = query.limit(limit).all()
            return embeddings
            
        except Exception as e:
            logger.error(f"Error getting domain embeddings: {e}")
            raise
        finally:
            db.close()
    
    async def delete_embedding(self, embedding_id: UUID) -> bool:
        """Delete embedding by ID"""
        try:
            db = next(get_db())
            embedding = db.query(Embedding).filter(Embedding.id == embedding_id).first()
            
            if embedding:
                db.delete(embedding)
                db.commit()
                logger.info(f"Deleted embedding with ID: {embedding_id}")
                return True
            else:
                logger.warning(f"Embedding with ID {embedding_id} not found")
                return False
                
        except Exception as e:
            logger.error(f"Error deleting embedding: {e}")
            raise
        finally:
            db.close()
    
    async def get_available_models(self) -> List[str]:
        """Get list of available embedding models"""
        return list(self.models.keys())
    
    async def get_model_info(self, model_name: str) -> Dict[str, Any]:
        """Get information about a specific model"""
        try:
            if model_name not in self.models:
                return {"error": "Model not loaded"}
            
            model = self.models[model_name]
            sample_text = "This is a sample text for testing."
            sample_embedding = model.encode(sample_text)
            
            return {
                "model_name": model_name,
                "dimensions": len(sample_embedding),
                "max_length": model.max_seq_length,
                "device": str(model.device),
                "loaded": True
            }
            
        except Exception as e:
            logger.error(f"Error getting model info: {e}")
            return {"error": str(e)}
    
    async def similarity_search(
        self,
        query_text: str,
        texts: List[str],
        model_name: str = "BAAI/bge-base-en-v1.5",
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """Find most similar texts to query"""
        try:
            # Generate embeddings
            query_embedding = await self.generate_embedding(query_text, model_name)
            text_embeddings = await self.generate_batch_embeddings(texts, model_name)
            
            # Calculate similarities
            similarities = []
            for i, text_embedding in enumerate(text_embeddings):
                similarity = np.dot(query_embedding, text_embedding) / (
                    np.linalg.norm(query_embedding) * np.linalg.norm(text_embedding)
                )
                similarities.append({
                    "text": texts[i],
                    "similarity": float(similarity),
                    "index": i
                })
            
            # Sort by similarity and return top_k
            similarities.sort(key=lambda x: x["similarity"], reverse=True)
            return similarities[:top_k]
            
        except Exception as e:
            logger.error(f"Error in similarity search: {e}")
            raise 