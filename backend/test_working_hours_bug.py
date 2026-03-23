"""
Test working hours calculation bug
"""
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("="*60)
print("Testing Working Hours Calculation")
print("="*60)

# Test clause
clause = """
THỜI GIAN LÀM VIỆC
Thứ 2 - Thứ 6, 8h/ngày.
"""

print(f"\nClause:")
print(clause)

# Test with Rule Engine
print("\n" + "="*60)
print("Testing with Rule Engine")
print("="*60)

from rules import RuleEngine

engine = RuleEngine()
context = {"region": "vung_4", "industry": "general"}

results = engine.check_clause(clause, context)

print(f"\nFound {len(results)} issues:")
for r in results:
    rd = r.to_dict()
    if not rd['passed']:
        print(f"\n  [{rd['severity'].upper()}] {rd['message']}")
        print(f"  Category: {rd['category']}")
        if rd.get('legal_reference'):
            print(f"  Legal: {rd['legal_reference']}")

# Manual calculation
print("\n" + "="*60)
print("Manual Calculation")
print("="*60)

print("\nInput: 'Thứ 2 - Thứ 6, 8h/ngày'")
print("Expected:")
print("  - Days: 5 (Mon-Fri)")
print("  - Hours/day: 8")
print("  - Total: 5 × 8 = 40 hours/week")
print("  - Limit: 48 hours/week")
print("  - Result: 40 < 48 → COMPLIANT ✅")

# Check what Rule Engine extracted
print("\n" + "="*60)
print("What did Rule Engine extract?")
print("="*60)

from rules.working_hours_rules import WorkingHoursRules
import re

# Try to extract like the rule does
text = clause.lower()

# Extract hours per day
hours_match = re.search(r'(\d+)\s*(?:giờ|h)(?:/|\s*mỗi\s*)(?:ngày|day)', text)
if hours_match:
    hours_per_day = float(hours_match.group(1))
    print(f"  Hours/day extracted: {hours_per_day}")
else:
    print("  Hours/day: NOT FOUND")

# Extract days per week
days_match = re.search(r'(\d+)\s*ngày(?:/|\s*mỗi\s*)tuần', text)
if days_match:
    days_per_week = float(days_match.group(1))
    print(f"  Days/week extracted: {days_per_week}")
else:
    print("  Days/week: NOT FOUND")
    
    # Try alternative pattern
    if 'thứ 2' in text and 'thứ 6' in text:
        print("  Found 'Thứ 2 - Thứ 6' pattern")
        print("  Should be: 5 days/week")

print("\n" + "="*60)
