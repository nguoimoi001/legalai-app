"""
Quick script to create test users for testing.
"""

from database import SessionLocal
from models import User, UserRole
from auth import get_password_hash
import uuid

def create_test_users():
    """Create test users"""
    db = SessionLocal()
    
    try:
        print("=" * 60)
        print("CREATING TEST USERS")
        print("=" * 60)
        
        # User 1: Regular viewer user
        user1_email = "user01@gmail.com"
        existing1 = db.query(User).filter(User.email == user1_email).first()
        
        if existing1:
            print(f"\n✅ User already exists: {user1_email}")
        else:
            user1 = User(
                id=str(uuid.uuid4()),
                email=user1_email,
                password_hash=get_password_hash("Mk123456@"),
                full_name="User 01",
                role=UserRole.viewer,
                department="General",
                is_active=True
            )
            db.add(user1)
            db.commit()
            print(f"\n✅ Created user:")
            print(f"   Email: {user1_email}")
            print(f"   Password: Mk123456@")
            print(f"   Role: viewer")
        
        # Summary
        print("\n" + "=" * 60)
        print("EXISTING ACCOUNTS")
        print("=" * 60)
        
        print("\n📋 Admin Account:")
        print("   Email: adnosnghia211004@gmail.com")
        print("   Password: AdnosNghia2004@")
        print("   Role: admin")
        
        print("\n📋 Test User Account:")
        print("   Email: user01@gmail.com")
        print("   Password: Mk123456@")
        print("   Role: viewer")
        
        print("\n" + "=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    create_test_users()
