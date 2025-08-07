#!/usr/bin/env python3
"""
Database initialization script
Creates tables and initializes default domains
"""

import sys
import os
from datetime import datetime

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import init_db, get_db
from models import User, Domain
from services.domain_service import DomainService
from services.auth_service import AuthService
from passlib.context import CryptContext

def init_database():
    """Initialize database tables"""
    try:
        print("🗄️  Creating database tables...")
        init_db()
        print("✅ Database tables created successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to create database tables: {e}")
        return False

def create_default_domains():
    """Create default domains"""
    try:
        print("🏢 Creating default domains...")
        
        # Get database session
        db = next(get_db())
        domain_service = DomainService(db)
        
        # Initialize default domains
        domains = domain_service.initialize_default_domains()
        
        print(f"✅ Created {len(domains)} default domains:")
        for domain in domains:
            print(f"   - {domain.name} ({domain.domain_type})")
        
        return True
    except Exception as e:
        print(f"❌ Failed to create default domains: {e}")
        return False

def create_admin_user():
    """Create a default admin user"""
    try:
        print("👤 Creating default admin user...")
        
        # Get database session
        db = next(get_db())
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        auth_service = AuthService(db, pwd_context)
        
        # Check if admin user already exists
        existing_admin = db.query(User).filter(User.email == "admin@domainai.com").first()
        if existing_admin:
            print("✅ Admin user already exists")
            return True
        
        # Create admin user
        from schemas import UserCreate
        
        admin_data = UserCreate(
            email="admin@domainai.com",
            username="admin",
            password="Admin123!@#",
            role="admin"
        )
        
        admin_user = auth_service.register_user(admin_data)
        print(f"✅ Created admin user: {admin_user.email}")
        print("   Username: admin")
        print("   Password: Admin123!@#")
        print("   ⚠️  Please change the password after first login!")
        
        return True
    except Exception as e:
        print(f"❌ Failed to create admin user: {e}")
        return False

def main():
    """Main initialization function"""
    print("🚀 Initializing Domain AI System Database...")
    print("=" * 60)
    
    steps = [
        ("Database Tables", init_database),
        ("Default Domains", create_default_domains),
        ("Admin User", create_admin_user),
    ]
    
    success_count = 0
    total_steps = len(steps)
    
    for step_name, step_func in steps:
        print(f"\n📋 Step: {step_name}")
        if step_func():
            success_count += 1
        else:
            print(f"❌ {step_name} failed")
    
    print("\n" + "=" * 60)
    print(f"📊 Initialization Results: {success_count}/{total_steps} steps completed")
    
    if success_count == total_steps:
        print("🎉 Database initialization completed successfully!")
        print("\n📝 Next steps:")
        print("   1. Start the backend server: python main.py")
        print("   2. Access the API docs at: http://localhost:8000/docs")
        print("   3. Login with admin credentials")
        print("   4. Begin building the frontend")
        return True
    else:
        print("⚠️  Some initialization steps failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 