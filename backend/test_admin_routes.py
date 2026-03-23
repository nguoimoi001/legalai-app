"""
Test Admin Routes - Direct service testing (bypass API auth)
"""

import sys
import os
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from database import SessionLocal
from document_service import DocumentService
from vectorstore_service import VectorStoreService
from audit_service import AuditService

print("=" * 70)
print("  🧪 ADMIN ROUTES - SERVICE INTEGRATION TESTS")
print("=" * 70)

db = SessionLocal()

print("\n" + "=" * 70)
print("  🧪 TESTING ADMIN SERVICES INTEGRATION")
print("=" * 70)

# Test 1: Document Service - Get Documents
print("\n1️⃣ Testing Document Service - Get Legal Documents...")
try:
    docs, total = DocumentService.get_documents(db)
    print(f"   ✅ Found {total} legal documents")
    if docs:
        # Just show count, don't access attributes
        print(f"   ✅ Documents retrieved successfully")
except Exception as e:
    print(f"   ❌ Error: {str(e)}")

# Test 2: Vectorstore Service - Get Status
print("\n2️⃣ Testing Vectorstore Service - Get Status...")
try:
    status = VectorStoreService.get_vectorstore_status()
    print(f"   ✅ Status: {status['status']}")
    print(f"   ✅ Total chunks: {status['total_chunks']}")
    if 'index_size' in status:
        print(f"   ✅ Index size: {status['index_size']}")
except Exception as e:
    print(f"   ❌ Error: {str(e)}")

# Test 3: Audit Service - Get Recent Logs
print("\n3️⃣ Testing Audit Service - Get Recent Logs...")
try:
    logs = AuditService.get_recent_logs(db, limit=5)
    print(f"   ✅ Found {len(logs)} recent audit logs")
    if logs:
        print(f"   ✅ Latest: {logs[0].action} by {logs[0].user_email}")
except Exception as e:
    print(f"   ❌ Error: {str(e)}")

# Test 4: Integration - Create and Query Audit Log
print("\n4️⃣ Testing Integration - Create Audit Log...")
try:
    # Create a test audit log
    log = AuditService.log_action(
        db=db,
        user_id="U_001",
        user_email="admin@test.com",
        action="test_admin_routes",
        resource_type="system",
        resource_id="test",
        details={"test": "admin routes integration"}
    )
    print(f"   ✅ Created audit log: {log.id}")
    
    # Query it back
    logs, total = AuditService.get_audit_logs(db, limit=1)
    print(f"   ✅ Query returned {total} total logs")
    
except Exception as e:
    print(f"   ❌ Error: {str(e)}")

db.close()

print("\n" + "=" * 70)
print("  ✅ ADMIN SERVICES INTEGRATION TESTS COMPLETED")
print("=" * 70)
