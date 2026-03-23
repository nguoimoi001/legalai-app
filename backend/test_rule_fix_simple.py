"""
Simple test to verify Rule Engine fix
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

from rules import RuleEngine

# Initialize Rule Engine
engine = RuleEngine()

# Test 1: Working hours that should PASS
test1 = """
ĐIỀU 5: THỜI GIAN LÀM VIỆC
Thứ 2 - Thứ 6, 8h/ngày.
"""

# Test 2: Working hours that should FAIL
test2 = """
ĐIỀU 5: THỜI GIAN LÀM VIỆC
Thứ 2 - Chủ nhật, 10h/ngày.
"""

context = {'region': 'vung_1', 'industry': 'it'}

print("="*60)
print("TEST 1: Compliant working hours (should have 0 violations)")
print("="*60)
results1 = engine.check_clause(test1, context)
filtered1 = [r for r in results1 if r.category.value != 'missing_info']
print(f"Total issues: {len(results1)}")
print(f"After filtering MISSING_INFO: {len(filtered1)}")
for r in filtered1:
    rd = r.to_dict()
    print(f"  [{rd['severity'].upper()}] {rd['message']}")

print("\n" + "="*60)
print("TEST 2: Violation (70h/week, should have violations)")
print("="*60)
results2 = engine.check_clause(test2, context)
filtered2 = [r for r in results2 if r.category.value != 'missing_info']
print(f"Total issues: {len(results2)}")
print(f"After filtering MISSING_INFO: {len(filtered2)}")
for r in filtered2:
    rd = r.to_dict()
    print(f"  [{rd['severity'].upper()}] {rd['message']}")

print("\n" + "="*60)
print("VERIFICATION:")
print("="*60)
if len(filtered1) == 0:
    print("✅ TEST 1 PASS: No violations for compliant clause")
else:
    print(f"❌ TEST 1 FAIL: Found {len(filtered1)} violations (expected 0)")

if len(filtered2) > 0:
    print("✅ TEST 2 PASS: Found violations for non-compliant clause")
else:
    print("❌ TEST 2 FAIL: No violations found (expected violations)")
