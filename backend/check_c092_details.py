"""
Check C_092 contract details
"""
import sys
from database import SessionLocal
from models import Contract, Clause

db = SessionLocal()

contract = db.query(Contract).filter(Contract.id == "C_092").first()

if contract:
    print("="*60)
    print(f"Contract: {contract.id}")
    print("="*60)
    print(f"Status: {contract.status.value}")
    print(f"Risk: High={contract.risk_high_count}, Med={contract.risk_medium_count}, Low={contract.risk_low_count}")
    
    clauses = db.query(Clause).filter(Clause.contract_id == "C_092").order_by(Clause.clause_number).all()
    
    for clause in clauses:
        print(f"\n{'='*60}")
        print(f"Clause {clause.clause_number}: {clause.clause_title}")
        print(f"{'='*60}")
        print(f"Risk: {clause.risk_level.value} ({clause.risk_score:.2f})")
        print(f"\nContent:")
        print(clause.clause_content[:150])
        print(f"\nExplanation:")
        print(clause.explanation[:300] if clause.explanation else "None")

db.close()
