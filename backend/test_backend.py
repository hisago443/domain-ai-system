#!/usr/bin/env python3
"""
Simple test script to verify backend foundation is working
"""

import sys
import os
from datetime import datetime

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_database_connection():
    """Test database connection"""
    try:
        from database import check_db_connection
        result = check_db_connection()
        print(f"✅ Database connection: {'SUCCESS' if result else 'FAILED'}")
        return result
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def test_models():
    """Test model imports"""
    try:
        from models import User, Domain, Conversation, Message, Document
        print("✅ All models imported successfully")
        return True
    except Exception as e:
        print(f"❌ Model import failed: {e}")
        return False

def test_schemas():
    """Test schema imports"""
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

def test_services():
    """Test service imports"""
    try:
        from services.auth_service import AuthService
        from services.domain_service import DomainService
        from services.conversation_service import ConversationService
        from services.document_service import DocumentService
        print("✅ All services imported successfully")
        return True
    except Exception as e:
        print(f"❌ Service import failed: {e}")
        return False

def test_main_app():
    """Test main app import"""
    try:
        from main import app
        print("✅ Main app imported successfully")
        return True
    except Exception as e:
        print(f"❌ Main app import failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🔍 Testing Backend Foundation...")
    print("=" * 50)
    
    tests = [
        ("Database Connection", test_database_connection),
        ("Models", test_models),
        ("Schemas", test_schemas),
        ("Services", test_services),
        ("Main App", test_main_app),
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
        print("🎉 All tests passed! Backend foundation is ready.")
        return True
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 