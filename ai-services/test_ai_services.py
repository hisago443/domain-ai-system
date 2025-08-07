#!/usr/bin/env python3
"""
Test AI Services
Comprehensive test script for AI services components
"""

import sys
import os
import asyncio
import time

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test all required imports"""
    print("🔍 Testing AI Services Imports...")
    
    try:
        import fastapi
        print("✅ FastAPI imported successfully")
    except Exception as e:
        print(f"❌ FastAPI import failed: {e}")
        return False
    
    try:
        from database import get_db, init_db
        print("✅ Database module imported successfully")
    except Exception as e:
        print(f"❌ Database import failed: {e}")
        return False
    
    try:
        from models import Embedding, VectorCollection, DocumentChunk, RAGSession
        print("✅ Models imported successfully")
    except Exception as e:
        print(f"❌ Models import failed: {e}")
        return False
    
    try:
        from schemas import (
            EmbeddingRequest, EmbeddingResponse,
            RAGRequest, RAGResponse,
            DocumentProcessResponse, VectorSearchRequest
        )
        print("✅ Schemas imported successfully")
    except Exception as e:
        print(f"❌ Schemas import failed: {e}")
        return False
    
    try:
        from services.embedding_service import EmbeddingService
        print("✅ EmbeddingService imported successfully")
    except Exception as e:
        print(f"❌ EmbeddingService import failed: {e}")
        return False
    
    try:
        from services.rag_service import RAGService
        print("✅ RAGService imported successfully")
    except Exception as e:
        print(f"❌ RAGService import failed: {e}")
        return False
    
    try:
        from services.document_processor import DocumentProcessor
        print("✅ DocumentProcessor imported successfully")
    except Exception as e:
        print(f"❌ DocumentProcessor import failed: {e}")
        return False
    
    try:
        from services.vector_service import VectorService
        print("✅ VectorService imported successfully")
    except Exception as e:
        print(f"❌ VectorService import failed: {e}")
        return False
    
    return True

async def test_embedding_service():
    """Test embedding service functionality"""
    print("\n🧠 Testing Embedding Service...")
    
    try:
        from services.embedding_service import EmbeddingService
        
        service = EmbeddingService()
        
        # Test single embedding generation
        test_text = "This is a test sentence for embedding generation."
        embedding = await service.generate_embedding(test_text)
        
        if embedding and len(embedding) > 0:
            print(f"✅ Single embedding generated: {len(embedding)} dimensions")
        else:
            print("❌ Single embedding generation failed")
            return False
        
        # Test batch embedding generation
        test_texts = [
            "First test sentence.",
            "Second test sentence.",
            "Third test sentence."
        ]
        
        embeddings = await service.generate_batch_embeddings(test_texts)
        
        if embeddings and len(embeddings) == len(test_texts):
            print(f"✅ Batch embeddings generated: {len(embeddings)} embeddings")
        else:
            print("❌ Batch embedding generation failed")
            return False
        
        # Test model info
        model_info = await service.get_model_info("BAAI/bge-base-en-v1.5")
        if model_info and "dimensions" in model_info:
            print(f"✅ Model info retrieved: {model_info['dimensions']} dimensions")
        else:
            print("❌ Model info retrieval failed")
            return False
        
        print("✅ Embedding service tests passed")
        return True
        
    except Exception as e:
        print(f"❌ Embedding service test failed: {e}")
        return False

async def test_document_processor():
    """Test document processor functionality"""
    print("\n📄 Testing Document Processor...")
    
    try:
        from services.document_processor import DocumentProcessor
        
        processor = DocumentProcessor()
        
        # Test text chunking
        test_text = "This is a test document. " * 50  # Create longer text
        chunks = await processor.extract_chunks(test_text, chunk_size=100, chunk_overlap=20)
        
        if chunks and len(chunks) > 1:
            print(f"✅ Text chunking successful: {len(chunks)} chunks created")
        else:
            print("❌ Text chunking failed")
            return False
        
        # Test supported formats
        formats = await processor.get_supported_formats()
        if formats:
            print(f"✅ Supported formats retrieved: {len(formats)} formats")
            for fmt in formats:
                print(f"   - {fmt['format']}: {'✅' if fmt['available'] else '❌'}")
        else:
            print("❌ Supported formats retrieval failed")
            return False
        
        print("✅ Document processor tests passed")
        return True
        
    except Exception as e:
        print(f"❌ Document processor test failed: {e}")
        return False

async def test_vector_service():
    """Test vector service functionality"""
    print("\n🔍 Testing Vector Service...")
    
    try:
        from services.vector_service import VectorService
        
        service = VectorService()
        
        # Test health check
        health = await service.health_check()
        print(f"✅ Vector service health: {health['status']}")
        
        # Test collection listing
        collections = await service.list_collections()
        print(f"✅ Collections listed: {len(collections)} collections")
        
        # Test mock search (since Qdrant might not be available)
        test_vector = [0.1] * 768  # Mock embedding vector
        search_results = await service.search_vectors(
            query_vector=test_vector,
            collection_name="test_collection",
            top_k=5
        )
        
        if search_results:
            print(f"✅ Vector search successful: {len(search_results)} results")
        else:
            print("⚠️ Vector search returned no results (expected if no data)")
        
        print("✅ Vector service tests passed")
        return True
        
    except Exception as e:
        print(f"❌ Vector service test failed: {e}")
        return False

async def test_rag_service():
    """Test RAG service functionality"""
    print("\n🤖 Testing RAG Service...")
    
    try:
        from services.rag_service import RAGService
        
        service = RAGService()
        
        # Test query processing
        test_query = "What is artificial intelligence?"
        response = await service.process_query(
            query=test_query,
            max_results=3,
            temperature=0.7
        )
        
        if response and hasattr(response, 'response'):
            print(f"✅ RAG query processed: {len(response.response)} characters")
        else:
            print("❌ RAG query processing failed")
            return False
        
        # Test chat processing
        chat_response = await service.process_chat(
            message="Tell me about machine learning",
            max_results=3,
            temperature=0.7
        )
        
        if chat_response and hasattr(chat_response, 'response'):
            print(f"✅ RAG chat processed: {len(chat_response.response)} characters")
        else:
            print("❌ RAG chat processing failed")
            return False
        
        print("✅ RAG service tests passed")
        return True
        
    except Exception as e:
        print(f"❌ RAG service test failed: {e}")
        return False

async def test_fastapi_app():
    """Test FastAPI app creation"""
    print("\n🚀 Testing FastAPI App...")
    
    try:
        from main import app
        
        # Test app creation
        if app:
            print("✅ FastAPI app created successfully")
            
            # Test health endpoint
            from fastapi.testclient import TestClient
            client = TestClient(app)
            
            response = client.get("/health")
            if response.status_code == 200:
                print("✅ Health endpoint working")
            else:
                print(f"❌ Health endpoint failed: {response.status_code}")
                return False
        else:
            print("❌ FastAPI app creation failed")
            return False
        
        print("✅ FastAPI app tests passed")
        return True
        
    except Exception as e:
        print(f"❌ FastAPI app test failed: {e}")
        return False

async def main():
    """Run all tests"""
    print("🧪 Testing AI Services Components...")
    print("=" * 50)
    
    tests = [
        ("Imports", test_imports),
        ("Embedding Service", test_embedding_service),
        ("Document Processor", test_document_processor),
        ("Vector Service", test_vector_service),
        ("RAG Service", test_rag_service),
        ("FastAPI App", test_fastapi_app)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            if asyncio.iscoroutinefunction(test_func):
                result = await test_func()
            else:
                result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("📊 Test Results:")
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"   {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Overall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All AI services tests passed!")
        return True
    else:
        print("⚠️ Some tests failed. Check the output above for details.")
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1) 