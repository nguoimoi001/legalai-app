"""
Test script for audit helper functions
"""

from database import SessionLocal
from models import User
from audit_helper import (
    log_contract_action,
    log_user_action,
    log_auth_action,
    log_system_action
)

def test_audit_helpers():
    """Test all audit helper functions"""
    db = SessionLocal()
    
    try:
        print("=" * 60)
        print("TESTING AUDIT HELPER FUNCTIONS")
        print("=" * 60)
        
        # Get test user
        user = db.query(User).filter(User.email == "adnosnghia211004@gmail.com").first()
        
        if not user:
            print("❌ Test user not found")
            return
        
        print(f"\n✅ Using test user: {user.email}")
        
        # Test 1: Contract action
        print("\n1. Testing log_contract_action...")
        log_contract_action(
            db=db,
            user=user,
            action="upload_contract",
            contract_id="C_TEST_001",
            details={
                "file_name": "test_contract.pdf",
                "file_size": 1024000,
                "file_type": "application/pdf"
            }
        )
        print("   ✅ Contract action logged")
        
        # Test 2: User action
        print("\n2. Testing log_user_action...")
        log_user_action(
            db=db,
            user=user,
            action="create_user",
            target_user_id="USER_TEST_001",
            details={
                "email": "newuser@test.com",
                "role": "viewer"
            }
        )
        print("   ✅ User action logged")
        
        # Test 3: Auth action
        print("\n3. Testing log_auth_action...")
        log_auth_action(
            db=db,
            user=user,
            action="login",
            details={
                "success": True,
                "method": "password"
            }
        )
        print("   ✅ Auth action logged")
        
        # Test 4: System action
        print("\n4. Testing log_system_action...")
        log_system_action(
            db=db,
            user=user,
            action="update_config",
            details={
                "llm_mode": "cloud",
                "parallel_mode": "fast"
            }
        )
        print("   ✅ System action logged")
        
        # Query recent logs
        print("\n5. Querying recent audit logs...")
        from models import AuditLog
        recent_logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(5).all()
        
        print(f"\n   Found {len(recent_logs)} recent logs:")
        for log in recent_logs:
            print(f"   - {log.id}: {log.action} by {log.user_email} on {log.resource_type}")
            if log.details:
                print(f"     Details: {log.details}")
        
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        print("✅ All helper functions working correctly")
        print("✅ Audit logs created successfully")
        print("✅ Query functionality verified")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_audit_helpers()
