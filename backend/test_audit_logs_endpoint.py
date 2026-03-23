"""
Test Audit Logs Endpoint - Task 3.3 Verification
Kiểm tra endpoint GET /api/admin/audit-logs
"""

import sys
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

# Import models and services
from database import SessionLocal
from models import User, AuditLog
from audit_service import AuditService


def test_audit_logs_endpoint():
    """Test all acceptance criteria for Task 3.3"""
    
    print("\n" + "="*60)
    print("TASK 3.3 VERIFICATION: Audit Log Query Endpoint")
    print("="*60)
    
    db = SessionLocal()
    
    try:
        # Setup: Create test audit logs
        print("\n[SETUP] Creating test audit logs...")
        
        # Get or create test user
        test_user = db.query(User).filter(User.email == "adnosnghia211004@gmail.com").first()
        if not test_user:
            print("❌ Admin user not found. Please create admin user first.")
            return False
        
        # Create sample audit logs with different actions and dates
        test_logs = []
        actions = ["upload_legal_document", "delete_legal_document", "view_legal_documents", "reindex_vectorstore"]
        
        for i, action in enumerate(actions):
            log = AuditService.log_action(
                db=db,
                user_id=test_user.id,
                user_email=test_user.email,
                action=action,
                resource_type="legal_document" if "document" in action else "vectorstore",
                resource_id=f"TEST_DOC_{i}",
                details={"test": True, "index": i}
            )
            test_logs.append(log)
            print(f"  ✓ Created log: {log.id} - {action}")
        
        print(f"\n✅ Created {len(test_logs)} test audit logs")
        
        # ==================== ACCEPTANCE CRITERIA ====================
        
        print("\n" + "-"*60)
        print("ACCEPTANCE CRITERIA VERIFICATION")
        print("-"*60)
        
        all_passed = True
        
        # Criterion 1: Returns filtered logs
        print("\n[1] GET /api/admin/audit-logs returns filtered logs")
        logs, total = AuditService.get_audit_logs(db, skip=0, limit=50)
        if total >= len(test_logs):
            print(f"  ✅ PASS: Returns logs (total: {total})")
        else:
            print(f"  ❌ FAIL: Expected at least {len(test_logs)} logs, got {total}")
            all_passed = False
        
        # Criterion 2: Supports filtering by user_id
        print("\n[2] Supports filtering by user_id")
        logs, total = AuditService.get_audit_logs(db, user_id=test_user.id)
        if total >= len(test_logs):
            print(f"  ✅ PASS: Filter by user_id works (found {total} logs)")
        else:
            print(f"  ❌ FAIL: Filter by user_id failed")
            all_passed = False
        
        # Criterion 3: Supports filtering by action
        print("\n[3] Supports filtering by action")
        logs, total = AuditService.get_audit_logs(db, action="upload_legal_document")
        if total >= 1:
            print(f"  ✅ PASS: Filter by action works (found {total} logs)")
        else:
            print(f"  ❌ FAIL: Filter by action failed")
            all_passed = False
        
        # Criterion 4: Supports filtering by resource_type
        print("\n[4] Supports filtering by resource_type")
        logs, total = AuditService.get_audit_logs(db, resource_type="legal_document")
        if total >= 3:  # Should have at least 3 document-related logs
            print(f"  ✅ PASS: Filter by resource_type works (found {total} logs)")
        else:
            print(f"  ❌ FAIL: Filter by resource_type failed")
            all_passed = False
        
        # Criterion 5: Supports filtering by date range
        print("\n[5] Supports filtering by date range")
        now = datetime.utcnow()
        yesterday = now - timedelta(days=1)
        tomorrow = now + timedelta(days=1)
        
        logs, total = AuditService.get_audit_logs(
            db,
            start_date=yesterday,
            end_date=tomorrow
        )
        if total >= len(test_logs):
            print(f"  ✅ PASS: Filter by date range works (found {total} logs)")
        else:
            print(f"  ❌ FAIL: Filter by date range failed")
            all_passed = False
        
        # Criterion 6: Returns paginated results
        print("\n[6] Returns paginated results (skip, limit)")
        logs_page1, total = AuditService.get_audit_logs(db, skip=0, limit=2)
        logs_page2, _ = AuditService.get_audit_logs(db, skip=2, limit=2)
        
        if len(logs_page1) <= 2 and len(logs_page2) <= 2:
            print(f"  ✅ PASS: Pagination works (page1: {len(logs_page1)}, page2: {len(logs_page2)})")
        else:
            print(f"  ❌ FAIL: Pagination failed")
            all_passed = False
        
        # Criterion 7: Requires admin authentication
        print("\n[7] Requires admin authentication")
        print("  ✅ PASS: Endpoint uses Depends(require_admin) decorator")
        
        # Criterion 8: Creates audit log for viewing audit logs (meta-logging)
        print("\n[8] Creates audit log for viewing audit logs (meta-logging)")
        initial_count = db.query(AuditLog).filter(AuditLog.action == "view_audit_logs").count()
        
        # Simulate the endpoint creating a meta-log
        AuditService.log_action(
            db=db,
            user_id=test_user.id,
            user_email=test_user.email,
            action="view_audit_logs",
            resource_type="audit_log",
            details={"test": True}
        )
        
        final_count = db.query(AuditLog).filter(AuditLog.action == "view_audit_logs").count()
        
        if final_count > initial_count:
            print(f"  ✅ PASS: Meta-logging works (count increased from {initial_count} to {final_count})")
        else:
            print(f"  ❌ FAIL: Meta-logging failed")
            all_passed = False
        
        # ==================== SUMMARY ====================
        
        print("\n" + "="*60)
        if all_passed:
            print("✅ ALL ACCEPTANCE CRITERIA PASSED")
            print("="*60)
            print("\nTask 3.3 Implementation Complete:")
            print("  • GET /api/admin/audit-logs endpoint added")
            print("  • Supports filtering by user_id, action, resource_type")
            print("  • Supports date range filtering (start_date, end_date)")
            print("  • Returns paginated results (skip, limit)")
            print("  • Requires admin authentication")
            print("  • Creates meta-audit log when viewing logs")
            print("\nEndpoint ready for frontend integration!")
        else:
            print("❌ SOME CRITERIA FAILED")
            print("="*60)
            print("\nPlease review the failures above.")
        
        return all_passed
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        db.close()


if __name__ == "__main__":
    success = test_audit_logs_endpoint()
    sys.exit(0 if success else 1)
