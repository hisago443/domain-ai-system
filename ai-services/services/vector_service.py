"""
Vector Service
Handles vector database operations using Qdrant
"""

import asyncio
import logging
from typing import List, Optional, Dict, Any
from uuid import UUID
import os
import json

try:
    from qdrant_client import QdrantClient
    from qdrant_client.models import (
        Distance, VectorParams, PointStruct,
        Filter, FieldCondition, MatchValue
    )
    QDRANT_AVAILABLE = True
except ImportError:
    QDRANT_AVAILABLE = False
    logging.warning("Qdrant client not available - vector operations disabled")

from sqlalchemy.orm import Session

from database import get_db
from models import VectorCollection, Embedding
from schemas import VectorSearchRequest, VectorSearchResponse

logger = logging.getLogger(__name__)

class VectorService:
    """Service for vector database operations"""
    
    def __init__(self):
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Qdrant client"""
        try:
            if QDRANT_AVAILABLE:
                # Get Qdrant connection details from environment
                qdrant_host = os.getenv("QDRANT_HOST", "localhost")
                qdrant_port = int(os.getenv("QDRANT_PORT", "6333"))
                
                self.client = QdrantClient(
                    host=qdrant_host,
                    port=qdrant_port
                )
                
                # Test connection
                self.client.get_collections()
                logger.info("Initialized Qdrant client successfully")
            else:
                logger.warning("Qdrant not available - using mock client")
                self.client = None
                
        except Exception as e:
            logger.error(f"Error initializing Qdrant client: {e}")
            self.client = None
    
    async def create_collection(
        self,
        collection_name: str,
        vector_size: int = 768,
        distance: str = "Cosine"
    ) -> bool:
        """Create a new vector collection"""
        try:
            if not self.client:
                logger.warning("Qdrant client not available")
                return False
            
            # Map distance string to Qdrant distance
            distance_map = {
                "Cosine": Distance.COSINE,
                "Euclidean": Distance.EUCLID,
                "Dot": Distance.DOT
            }
            
            qdrant_distance = distance_map.get(distance, Distance.COSINE)
            
            # Create collection
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(
                    size=vector_size,
                    distance=qdrant_distance
                )
            )
            
            # Save collection metadata to database
            await self._save_collection_metadata(
                name=collection_name,
                vector_size=vector_size,
                distance=distance
            )
            
            logger.info(f"Created collection: {collection_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error creating collection {collection_name}: {e}")
            return False
    
    async def delete_collection(self, collection_name: str) -> bool:
        """Delete a vector collection"""
        try:
            if not self.client:
                logger.warning("Qdrant client not available")
                return False
            
            # Delete from Qdrant
            self.client.delete_collection(collection_name=collection_name)
            
            # Remove from database
            await self._delete_collection_metadata(collection_name)
            
            logger.info(f"Deleted collection: {collection_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting collection {collection_name}: {e}")
            return False
    
    async def upsert_vectors(
        self,
        vectors: List[Dict[str, Any]],
        collection_name: str
    ) -> bool:
        """Upsert vectors into a collection"""
        try:
            if not self.client:
                logger.warning("Qdrant client not available")
                return False
            
            # Prepare points for Qdrant
            points = []
            for vector_data in vectors:
                point = PointStruct(
                    id=vector_data.get("id", str(len(points))),
                    vector=vector_data["vector"],
                    payload={
                        "text": vector_data.get("text", ""),
                        "metadata": vector_data.get("metadata", {}),
                        "source": vector_data.get("source", ""),
                        "domain_id": str(vector_data.get("domain_id", "")) if vector_data.get("domain_id") else None
                    }
                )
                points.append(point)
            
            # Upsert points
            self.client.upsert(
                collection_name=collection_name,
                points=points
            )
            
            logger.info(f"Upserted {len(points)} vectors to collection: {collection_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error upserting vectors: {e}")
            return False
    
    async def search_vectors(
        self,
        query_vector: List[float],
        collection_name: str,
        top_k: int = 10,
        score_threshold: float = 0.5
    ) -> List[Dict[str, Any]]:
        """Search for similar vectors"""
        try:
            if not self.client:
                logger.warning("Qdrant client not available")
                return self._mock_search_results(query_vector, top_k)
            
            # Perform search
            search_results = self.client.search(
                collection_name=collection_name,
                query_vector=query_vector,
                limit=top_k,
                score_threshold=score_threshold
            )
            
            # Format results
            results = []
            for result in search_results:
                results.append({
                    "id": result.id,
                    "score": result.score,
                    "text": result.payload.get("text", ""),
                    "source": result.payload.get("source", ""),
                    "metadata": result.payload.get("metadata", {}),
                    "domain_id": result.payload.get("domain_id")
                })
            
            logger.info(f"Found {len(results)} similar vectors")
            return results
            
        except Exception as e:
            logger.error(f"Error searching vectors: {e}")
            return []
    
    def _mock_search_results(
        self,
        query_vector: List[float],
        top_k: int
    ) -> List[Dict[str, Any]]:
        """Generate mock search results for testing"""
        return [
            {
                "id": f"mock_{i}",
                "score": 0.8 - (i * 0.1),
                "text": f"Mock document content {i}",
                "source": "mock_source",
                "metadata": {"type": "mock"},
                "domain_id": None
            }
            for i in range(min(top_k, 3))
        ]
    
    async def get_collection_info(self, collection_name: str) -> Dict[str, Any]:
        """Get information about a collection"""
        try:
            if not self.client:
                return {"error": "Qdrant client not available"}
            
            # Get collection info from Qdrant
            collection_info = self.client.get_collection(collection_name=collection_name)
            
            # Get collection statistics
            collection_stats = self.client.get_collection(collection_name=collection_name)
            
            return {
                "name": collection_name,
                "vector_size": collection_info.config.params.vectors.size,
                "distance": str(collection_info.config.params.vectors.distance),
                "points_count": collection_stats.points_count,
                "segments_count": collection_stats.segments_count,
                "status": collection_info.status
            }
            
        except Exception as e:
            logger.error(f"Error getting collection info: {e}")
            return {"error": str(e)}
    
    async def list_collections(self) -> List[Dict[str, Any]]:
        """List all collections"""
        try:
            if not self.client:
                return []
            
            collections = self.client.get_collections()
            
            collection_list = []
            for collection in collections.collections:
                collection_list.append({
                    "name": collection.name,
                    "status": collection.status
                })
            
            return collection_list
            
        except Exception as e:
            logger.error(f"Error listing collections: {e}")
            return []
    
    async def _save_collection_metadata(
        self,
        name: str,
        vector_size: int,
        distance: str
    ):
        """Save collection metadata to database"""
        try:
            db = next(get_db())
            
            # Check if collection already exists
            existing = db.query(VectorCollection).filter(
                VectorCollection.name == name
            ).first()
            
            if existing:
                # Update existing collection
                existing.vector_dimensions = vector_size
                existing.metadata = {
                    **existing.metadata,
                    "distance": distance
                }
            else:
                # Create new collection record
                collection = VectorCollection(
                    name=name,
                    embedding_model="BAAI/bge-base-en-v1.5",
                    vector_dimensions=vector_size,
                    metadata={"distance": distance}
                )
                db.add(collection)
            
            db.commit()
            
        except Exception as e:
            logger.error(f"Error saving collection metadata: {e}")
        finally:
            db.close()
    
    async def _delete_collection_metadata(self, collection_name: str):
        """Delete collection metadata from database"""
        try:
            db = next(get_db())
            
            collection = db.query(VectorCollection).filter(
                VectorCollection.name == collection_name
            ).first()
            
            if collection:
                db.delete(collection)
                db.commit()
                
        except Exception as e:
            logger.error(f"Error deleting collection metadata: {e}")
        finally:
            db.close()
    
    async def get_vector_statistics(self) -> Dict[str, Any]:
        """Get vector database statistics"""
        try:
            if not self.client:
                return {"error": "Qdrant client not available"}
            
            collections = self.client.get_collections()
            total_collections = len(collections.collections)
            
            total_points = 0
            for collection in collections.collections:
                try:
                    stats = self.client.get_collection(collection_name=collection.name)
                    total_points += stats.points_count
                except:
                    pass
            
            return {
                "total_collections": total_collections,
                "total_points": total_points,
                "collections": [
                    {
                        "name": col.name,
                        "status": col.status
                    }
                    for col in collections.collections
                ]
            }
            
        except Exception as e:
            logger.error(f"Error getting vector statistics: {e}")
            return {"error": str(e)}
    
    async def health_check(self) -> Dict[str, Any]:
        """Check vector service health"""
        try:
            if not self.client:
                return {
                    "status": "unavailable",
                    "error": "Qdrant client not initialized"
                }
            
            # Test connection
            self.client.get_collections()
            
            return {
                "status": "healthy",
                "client_available": True,
                "collections_count": len(self.client.get_collections().collections)
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "client_available": self.client is not None
            } 