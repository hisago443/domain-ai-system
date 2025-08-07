#!/usr/bin/env python3
"""
Basic test script to verify core components are working
"""

import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_fastapi_import():
    """Test FastAPI import"""
    try:
        import fastapi
        print("✅ FastAPI imported successfully")
        return True
    except Exception as e:
        print(f"❌ FastAPI import failed: {e}")
        return False

def test_pydantic_schemas():
    """Test Pydantic schema imports"""
    try:
        from schemas import (
            UserCreate, UserResponse, UserLogin,
            DomainCreate, DomainResponse,
            ConversationCreate, ConversationResponse,
            MessageCreate, MessageResponse,
            DocumentCreate, DocumentResponse
        )
        print("✅ All schemas imported successfully")
        return True
    except Exception as e:
        print(f"❌ Schema import failed: {e}")
        return False

def test_jwt_import():
    """Test JWT import"""
    try:
        import jwt
        print("✅ PyJWT imported successfully")
        return True
    except Exception as e:
        print(f"❌ PyJWT import failed: {e}")
        return False

def test_schema_validation():
    """Test basic schema validation"""
    try:
        from schemas import UserCreate
        from pydantic import ValidationError
        
        # Test valid user creation
        user_data = {
            "email": "test@example.com",
            "username": "testuser",
            "password": "Test123!@#",
            "role": "standard"
        }
        user = UserCreate(**user_data)
        print("✅ Schema validation working")
        return True
    except Exception as e:
        print(f"❌ Schema validation failed: {e}")
        return False

def test_fastapi_app():
    """Test FastAPI app creation"""
    try:
        from fastapi import FastAPI
        app = FastAPI(title="Test App")
        print("✅ FastAPI app created successfully")
        return True
    except Exception as e:
        print(f"❌ FastAPI app creation failed: {e}")
        return False

def main():
    """Run all basic tests"""
    print("🔍 Testing Basic Backend Components...")
    print("=" * 50)
    
    tests = [
        ("FastAPI Import", test_fastapi_import),
        ("PyJWT Import", test_jwt_import),
        ("Pydantic Schemas", test_pydantic_schemas),
        ("Schema Validation", test_schema_validation),
        ("FastAPI App", test_fastapi_app),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🧪 Testing {test_name}...")
        if test_func():
            passed += 1
        else:
            print(f"❌ {test_name} test failed")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All basic tests passed! Core components are working.")
        print("\n📝 Next steps:")
        print("   1. Set up PostgreSQL database")
        print("   2. Install full requirements")
        print("   3. Run database initialization")
        print("   4. Start the complete backend")
        return True
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 