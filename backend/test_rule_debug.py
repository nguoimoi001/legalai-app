"""
Debug Rule Engine to see what issues it finds
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

from rules import RuleEngine

# Initialize Rule Engine
engine = RuleEngine()

# Test clause
test_clause = """
ĐIỀU 5: THỜI GIAN LÀM VIỆC
Thứ 2 - Thứ 6, 8h/ngày.
"""

context = {
    'region': 'vung_1',
    'industry': 'it'
}

print("="*60)
print("Testing Rule Engine")
print("="*60)
print(f"Clause: {test_clause.strip()}")
print(f"Context: {context}")

# Run rules
results = engine.check_clause(test_clause, context)

print(f"\nFound {len(results)} total issues:")
for r in results:
    rd = r.to_dict()
    print(f"\n  [{rd['severity'].upper()}] {rd['message']}")
    print(f"  Category: {rd['category']}")
    print(f"  Passed: {rd['passed']}")

# Filter out missing_info
filtered = [r for r in results if r.category.value != 'missing_info']
print(f"\n\nAfter filtering MISSING_INFO: {len(filtered)} issues:")
for r in filtered:
    rd = r.to_dict()
    print(f"\n  [{rd['severity'].upper()}] {rd['message']}")
    print(f"  Category: {rd['category']}")
    print(f"  Passed: {rd['passed']}")
