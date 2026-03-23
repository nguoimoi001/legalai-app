"""
Check failed contracts to see what went wrong
"""
import sys
from database import SessionLocal
from models import Contract, ContractStatus

db = SessionLocal()

print("="*60)
print("Checking Recent Contracts")
print("="*60)

# Get last 5 contracts
contracts = db.query(Contract).order_by(Contract.uploaded_at.desc()).limit(5).all()

for c in contracts:
    print(f"\nContract: {c.id}")
    print(f"  File: {c.file_name}")
    print(f"  Status: {c.status.value}")
    print(f"  Progress: {c.processing_progress}%")
    print(f"  Message: {c.processing_message}")
    
    if c.status == ContractStatus.failed:
        print(f"  ❌ ERROR: {c.error_message}")
    elif c.status == ContractStatus.processing:
        print(f"  ⏳ Still processing...")
    elif c.status == ContractStatus.completed:
        print(f"  ✅ Completed - {c.total_clauses} clauses")

db.close()

print("\n" + "="*60)
