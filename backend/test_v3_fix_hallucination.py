"""
Test V3 fix for LLM hallucination issue
Tests that Rule Engine results are properly respected by LLM
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

from ai_service_v3 import LegalAIServiceV3

# Initialize V3
print("Initializing AI Service V3...")
ai_service = LegalAIServiceV3()

# Test clause: Working hours that should PASS
test_clause = """
ĐIỀU 5: THỜI GIAN LÀM VIỆC
Thứ 2 - Thứ 6, 8h/ngày.
"""

print("\n" + "="*60)
print("TEST: Working Hours Clause (Should be LOW risk)")
print("="*60)
print(f"Clause: {test_clause.strip()}")

# Analyze with context
context = {
    'region': 'vung_1',
    'industry': 'it'
}

result = ai_service.analyze_clause(test_clause, clause_number=1, context=context)

print("\n" + "="*60)
print("RESULT:")
print("="*60)
print(f"Risk Level: {result['risk_level'].upper()}")
print(f"Risk Score: {result['risk_score']:.2f}")
print(f"Category: {result['category']}")
print(f"\nExplanation:")
print(result['explanation'])
print(f"\nRule Findings:")
print(f"  Total Issues: {result['rule_findings']['total_issues']}")
print(f"  Critical: {result['rule_findings']['critical_count']}")
print(f"  High: {result['rule_findings']['high_count']}")
print(f"  Medium: {result['rule_findings']['medium_count']}")

# Verify correctness
print("\n" + "="*60)
print("VERIFICATION:")
print("="*60)

expected_risk = 'low'
actual_risk = result['risk_level']

if actual_risk == expected_risk:
    print(f"✅ PASS: Risk level is {actual_risk} (expected {expected_risk})")
else:
    print(f"❌ FAIL: Risk level is {actual_risk} (expected {expected_risk})")

if result['rule_findings']['total_issues'] == 0:
    print(f"✅ PASS: Rule Engine found 0 issues (correct)")
else:
    print(f"❌ FAIL: Rule Engine found {result['rule_findings']['total_issues']} issues (should be 0)")

if result['risk_score'] < 0.4:
    print(f"✅ PASS: Risk score is {result['risk_score']:.2f} (< 0.4)")
else:
    print(f"❌ FAIL: Risk score is {result['risk_score']:.2f} (should be < 0.4)")
