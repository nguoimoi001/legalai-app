"""
Test V3 directly to see what's happening
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

from ai_service_v3 import LegalAIServiceV3

# Initialize
print("Initializing V3...")
service = LegalAIServiceV3()

# Test clause
clause = """
THỜI GIAN LÀM VIỆC
Thứ 2 - Thứ 6, 8h/ngày.
"""

context = {'region': 'vung_1', 'industry': 'it'}

print("\n" + "="*60)
print("Testing Clause")
print("="*60)
print(clause.strip())

# Analyze
result = service.analyze_clause(clause, clause_number=5, context=context)

print("\n" + "="*60)
print("RESULT")
print("="*60)
print(f"Risk Level: {result['risk_level']}")
print(f"Risk Score: {result['risk_score']:.2f}")
print(f"\nRule Findings:")
print(f"  Total: {result['rule_findings']['total_issues']}")
print(f"  Critical: {result['rule_findings']['critical_count']}")
print(f"  High: {result['rule_findings']['high_count']}")
print(f"\nExplanation:")
print(result['explanation'][:200])
