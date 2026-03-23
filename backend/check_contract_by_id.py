"""
Check specific contract by ID
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

from database import SessionLocal
from models import Contract, Clause

db = SessionLocal()

# Check last few contracts
contracts = db.query(Contract).order_by(Contract.created_at.desc()).limit(5).all()

print("="*60)
print("Recent Contracts:")
print("="*60)
for c in contracts:
    print(f"\n{c.id}: {c.file_name}")
    print(f"  Status: {c.status.value}")
    print(f"  Risk: High={c.risk_high_count}, Med={c.risk_medium_count}, Low={c.risk_low_count}")

# Ask user which one to check
contract_id = input("\nEnter contract ID to check (e.g., C_095): ").strip()

contract = db.query(Contract).filter(Contract.id == contract_id).first()

if not contract:
    print(f"Contract {contract_id} not found!")
    sys.exit(1)

print("\n" + "="*60)
print(f"Contract: {contract.id}")
print("="*60)
print(f"File: {contract.file_name}")
print(f"Status: {contract.status.value}")
print(f"Risk: High={contract.risk_high_count}, Med={contract.risk_medium_count}, Low={contract.risk_low_count}")

clauses = db.query(Clause).filter(Clause.contract_id == contract_id).order_by(Clause.clause_number).all()

for clause in clauses:
    print(f"\n{'='*60}")
    print(f"Clause {clause.clause_number}: {clause.clause_title}")
    print(f"{'='*60}")
    print(f"Risk: {clause.risk_level.value} ({clause.risk_score:.2f})")
    print(f"\nContent:")
    print(clause.clause_content[:200])
    print(f"\nExplanation:")
    print(clause.explanation[:300] if clause.explanation else "None")

db.close()
