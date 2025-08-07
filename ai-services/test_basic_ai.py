#!/usr/bin/env python3
"""
Basic AI Services Test
Tests core structure without heavy dependencies
"""

import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_basic_imports():
    """Test basic imports that don't require heavy dependencies"""
    print("🔍 Testing Basic AI Services Imports...")
    
    try:
        import fastapi
        print("✅ FastAPI imported successfully")
    except Exception as e:
        print(f"❌ FastAPI import failed: {e}")
        return False
    
    try:
        from pydantic import BaseModel
        print("✅ Pydantic imported successfully")
    except Exception as e:
        print(f"❌ Pydantic import failed: {e}")
        return False
    
    try:
        import uvicorn
        print("✅ Uvicorn imported successfully")
    except Exception as e:
        print(f"❌ Uvicorn import failed: {e}")
        return False
    
    return True

def test_schema_validation():
    """Test Pydantic schema validation"""
    print("\n📋 Testing Schema Validation...")
    
    try:
        from schemas import EmbeddingRequest, RAGRequest, DocumentProcessResponse
        
        # Test EmbeddingRequest
        embedding_req = EmbeddingRequest(
            text="Test text for embedding",
            model_name="BAAI/bge-base-en-v1.5"
        )
        print("✅ EmbeddingRequest schema validation passed")
        
        # Test RAGRequest
        rag_req = RAGRequest(
            query="What is AI?",
            max_results=5,
            temperature=0.7
        )
        print("✅ RAGRequest schema validation passed")
        
        # Test DocumentProcessResponse
        doc_response = DocumentProcessResponse(
            text_content="Test content",
            chunks=["chunk1", "chunk2"],
            metadata={"test": "data"},
            processing_time=1.5,
            word_count=10,
            chunk_count=2
        )
        print("✅ DocumentProcessResponse schema validation passed")
        
        return True
        
    except Exception as e:
        print(f"❌ Schema validation failed: {e}")
        return False

def test_fastapi_app_creation():
    """Test FastAPI app creation without heavy dependencies"""
    print("\n🚀 Testing FastAPI App Creation...")
    
    try:
        # Create a minimal FastAPI app for testing
        from fastapi import FastAPI
        from fastapi.middleware.cors import CORSMiddleware
        
        app = FastAPI(
            title="AI Services Test",
            description="Test AI services",
            version="1.0.0"
        )
        
        # Add CORS middleware
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["http://localhost:3000"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
        # Add a simple health endpoint
        @app.get("/health")
        async def health_check():
            return {"status": "healthy", "service": "ai-services"}
        
        print("✅ FastAPI app created successfully")
        
        # Test the health endpoint
        from fastapi.testclient import TestClient
        client = TestClient(app)
        response = client.get("/health")
        
        if response.status_code == 200:
            print("✅ Health endpoint working")
            return True
        else:
            print(f"❌ Health endpoint failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ FastAPI app test failed: {e}")
        return False

def test_file_structure():
    """Test that all required files exist"""
    print("\n📁 Testing File Structure...")
    
    required_files = [
        "main.py",
        "database.py",
        "models.py",
        "schemas.py",
        "requirements.txt",
        "services/__init__.py",
        "services/embedding_service.py",
        "services/rag_service.py",
        "services/document_processor.py",
        "services/vector_service.py"
    ]
    
    missing_files = []
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path} exists")
        else:
            print(f"❌ {file_path} missing")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n⚠️ Missing files: {missing_files}")
        return False
    else:
        print("✅ All required files present")
        return True

def test_code_syntax():
    """Test that Python files have valid syntax"""
    print("\n🐍 Testing Code Syntax...")
    
    python_files = [
        "main.py",
        "database.py",
        "models.py",
        "schemas.py",
        "services/embedding_service.py",
        "services/rag_service.py",
        "services/document_processor.py",
        "services/vector_service.py"
    ]
    
    syntax_errors = []
    
    for file_path in python_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Try to compile the code
            compile(content, file_path, 'exec')
            print(f"✅ {file_path} syntax valid")
            
        except SyntaxError as e:
            print(f"❌ {file_path} syntax error: {e}")
            syntax_errors.append((file_path, e))
        except Exception as e:
            print(f"❌ {file_path} error: {e}")
            syntax_errors.append((file_path, e))
    
    if syntax_errors:
        print(f"\n⚠️ Syntax errors found: {len(syntax_errors)}")
        return False
    else:
        print("✅ All Python files have valid syntax")
        return True

def main():
    """Run all basic tests"""
    print("🧪 Testing AI Services Basic Components...")
    print("=" * 50)
    
    tests = [
        ("Basic Imports", test_basic_imports),
        ("Schema Validation", test_schema_validation),
        ("FastAPI App Creation", test_fastapi_app_creation),
        ("File Structure", test_file_structure),
        ("Code Syntax", test_code_syntax)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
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
        print("🎉 All basic AI services tests passed!")
        print("\n📝 Next steps:")
        print("   1. Install AI dependencies: pip install -r requirements.txt")
        print("   2. Set up PostgreSQL with pgvector")
        print("   3. Install and configure Ollama")
        print("   4. Install and configure Qdrant")
        print("   5. Run full test suite: python test_ai_services.py")
        return True
    else:
        print("⚠️ Some basic tests failed. Check the output above for details.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 