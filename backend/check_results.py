"""Check analysis results for the latest contract."""
from database import SessionLocal
from models import Clause, Contract

db = SessionLocal()

# Get latest contract
c = db.query(Contract).order_by(Contract.created_at.desc()).first()
print(f"Contract: {c.id}  status={c.status.value}  clauses={c.total_clauses}")
print(f"Risk: H={c.risk_high_count} M={c.risk_medium_count} L={c.risk_low_count}")
print(f"Overall score: {c.overall_risk_score}")
print()

clauses = (
    db.query(Clause)
    .filter(Clause.contract_id == c.id)
    .order_by(Clause.position_index)
    .all()
)

fallback_count = 0
for cl in clauses:
    expl = (cl.explanation or "")
    is_fallback = (
        "LLM không phản hồi" in expl
        or "Không thể phân tích" in expl
        or expl.strip() == ""
    )
    if is_fallback:
        fallback_count += 1
    flag = "FALLBACK" if is_fallback else "OK"
    print(f"  Clause {cl.clause_number}: risk={cl.risk_level.value:6s} score={cl.risk_score:.2f} [{flag}]")
    print(f"    title: {cl.clause_title or 'N/A'}")
    print(f"    expl:  {expl[:120]}")
    refs = cl.legal_references or []
    if refs:
        print(f"    refs:  {refs}")
    print()

print(f"SUMMARY: {len(clauses)} clauses, {fallback_count} FALLBACK, {len(clauses)-fallback_count} OK")
db.close()
