"""
Re-analyze contract C_052 with the new 8-stage pipeline.
Deletes old clause results and re-runs analysis.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from database import SessionLocal
from models import Clause, Contract, ContractStatus, RiskLevel
from contract_processor import contract_processor
from ai_service_v2 import get_ai_service
from datetime import datetime

CONTRACT_ID = "C_052"

db = SessionLocal()
ai = get_ai_service()

# 1) Get contract
contract = db.query(Contract).filter(Contract.id == CONTRACT_ID).first()
if not contract:
    print(f"Contract {CONTRACT_ID} not found!")
    sys.exit(1)

print(f"Contract: {contract.id}")
print(f"File: {contract.file_path}")
print(f"Old status: {contract.status.value}")

# 2) Delete old clauses
old_count = db.query(Clause).filter(Clause.contract_id == CONTRACT_ID).delete()
db.commit()
print(f"Deleted {old_count} old clauses")

# 3) Extract text
file_path = contract.file_path
if not os.path.exists(file_path):
    file_path = os.path.join("uploads", os.path.basename(contract.file_path))
print(f"Extracting text from: {file_path}")
text = contract_processor.extract_text(file_path)
print(f"Extracted {len(text)} characters")

# 4) Split clauses
clauses_data = contract_processor.split_clauses(text)
print(f"Found {len(clauses_data)} clauses")

# 5) Analyze with NEW pipeline
print(f"\n{'='*60}")
print(f"ANALYZING {len(clauses_data)} CLAUSES WITH 8-STAGE RAG PIPELINE")
print(f"{'='*60}\n")

contract.status = ContractStatus.processing
db.commit()

analysis = ai.analyze_contract(clauses_data)

# 6) Save results
for idx, clause_data in enumerate(analysis["clause_analyses"], 1):
    clause_id = f"CL_{CONTRACT_ID}_{str(idx).zfill(3)}"
    
    raw_category = clause_data.get("category", "")
    if raw_category and "|" in raw_category:
        category = raw_category.split("|")[0].strip()
    else:
        category = raw_category

    clause = Clause(
        id=clause_id,
        contract_id=CONTRACT_ID,
        clause_number=str(clause_data["clause_number"]),
        clause_title=clause_data.get("clause_title"),
        clause_content=clause_data["clause_text"],
        position_index=idx,
        category=category,
        risk_level=RiskLevel(clause_data["risk_level"]),
        risk_score=clause_data["risk_score"],
        explanation=clause_data.get("explanation"),
        legal_references=clause_data.get("legal_references", []),
        recommendations=clause_data.get("recommendations"),
    )
    db.add(clause)

contract.status = ContractStatus.completed
contract.processing_completed_at = datetime.utcnow()
contract.total_clauses = analysis["total_clauses"]
contract.risk_high_count = analysis["risk_high_count"]
contract.risk_medium_count = analysis["risk_medium_count"]
contract.risk_low_count = analysis["risk_low_count"]
contract.overall_risk_score = analysis["overall_risk_score"]

db.commit()

# 7) Print results
print(f"\n{'='*60}")
print(f"RE-ANALYSIS COMPLETE")
print(f"{'='*60}")
print(f"Total: {analysis['total_clauses']} clauses")
print(f"Risk: H={analysis['risk_high_count']} M={analysis['risk_medium_count']} L={analysis['risk_low_count']}")
print(f"Overall score: {analysis['overall_risk_score']:.2f}")
print(f"Avg confidence: {analysis['average_confidence']:.2f}")
print()

for ca in analysis["clause_analyses"]:
    fallback = ca.get("is_fallback", False)
    flag = "FALLBACK" if fallback else "OK"
    print(f"  Clause {ca['clause_number']}: risk={ca['risk_level']:6s} score={ca['risk_score']:.2f} conf={ca.get('confidence',0):.2f} [{flag}]")
    print(f"    {(ca.get('explanation',''))[:120]}")
    if ca.get("legal_references"):
        print(f"    refs: {ca['legal_references']}")
    print()

db.close()
print("Done! Refresh the page in Flutter to see new results.")
