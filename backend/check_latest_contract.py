"""
Check latest contract details
"""
import sys
from database import SessionLocal
from models import Contract, Clause

db = SessionLocal()

# Get latest contract
contract = db.query(Contract).order_by(Contract.uploaded_at.desc()).first()

if contract:
    print("="*60)
    print(f"Latest Contract: {contract.id}")
    print("="*60)
    print(f"File: {contract.file_name}")
    print(f"Status: {contract.status.value}")
    print(f"Total clauses: {contract.total_clauses}")
    print(f"Risk: High={contract.risk_high_count}, Med={contract.risk_medium_count}, Low={contract.risk_low_count}")
    
    # Get clause 5 (THỜI GIAN LÀM VIỆC)
    clause5 = db.query(Clause).filter(
        Clause.contract_id == contract.id,
        Clause.clause_number == '5'
    ).first()
    
    if clause5:
        print("\n" + "="*60)
        print("Clause 5: THỜI GIAN LÀM VIỆC")
        print("="*60)
        print(f"Title: {clause5.clause_title}")
        print(f"Risk Level: {clause5.risk_level.value}")
        print(f"Risk Score: {clause5.risk_score}")
        print(f"\nContent:")
        print(clause5.clause_content[:200])
        print(f"\nExplanation:")
        print(clause5.explanation[:500] if clause5.explanation else "None")
        print(f"\nLegal References:")
        for ref in (clause5.legal_references or []):
            print(f"  - {ref}")

db.close()
