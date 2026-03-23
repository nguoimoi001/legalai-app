"""
Test Fairness Rules
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

from rules import RuleEngine

engine = RuleEngine()

print(f"Loaded {len(engine.rules)} rules")

# Test 1: Vague salary
test1 = """
LƯƠNG VÀ CHẾ ĐỘ
Lương cơ bản: Theo quyết định của Công ty tại từng thời điểm.
Phụ cấp: Có thể có hoặc không tùy tình hình kinh doanh.
"""

print("\n" + "="*60)
print("TEST 1: Vague Salary (Should FAIL)")
print("="*60)
results = engine.check_clause(test1, {})
filtered = [r for r in results if r.category.value != 'missing_info']
print(f"Found {len(filtered)} issues:")
for r in filtered:
    rd = r.to_dict()
    print(f"\n  [{rd['severity'].upper()}] {rd['message']}")
    print(f"  Rule: {rd['rule_id']}")

# Test 2: Vague payment terms
test2 = """
LƯƠNG
Thời gian trả lương: Không cố định, tùy theo tình hình tài chính của Công ty.
"""

print("\n" + "="*60)
print("TEST 2: Vague Payment Terms (Should FAIL)")
print("="*60)
results = engine.check_clause(test2, {})
filtered = [r for r in results if r.category.value != 'missing_info']
print(f"Found {len(filtered)} issues:")
for r in filtered:
    rd = r.to_dict()
    print(f"\n  [{rd['severity'].upper()}] {rd['message']}")
    print(f"  Rule: {rd['rule_id']}")

# Test 3: Excessive penalty
test3 = """
ĐÀO TẠO
Nếu nghỉ việc trước thời hạn: Phải hoàn trả 200% chi phí đào tạo.
"""

print("\n" + "="*60)
print("TEST 3: Excessive Penalty (Should FAIL)")
print("="*60)
results = engine.check_clause(test3, {})
filtered = [r for r in results if r.category.value != 'missing_info']
print(f"Found {len(filtered)} issues:")
for r in filtered:
    rd = r.to_dict()
    print(f"\n  [{rd['severity'].upper()}] {rd['message']}")
    print(f"  Rule: {rd['rule_id']}")

# Test 4: Good salary clause
test4 = """
LƯƠNG
Lương cơ bản: 15.000.000 VNĐ/tháng
Trả lương: Ngày 5 hàng tháng
"""

print("\n" + "="*60)
print("TEST 4: Good Salary Clause (Should PASS)")
print("="*60)
results = engine.check_clause(test4, {})
filtered = [r for r in results if r.category.value != 'missing_info']
print(f"Found {len(filtered)} issues:")
for r in filtered:
    rd = r.to_dict()
    print(f"\n  [{rd['severity'].upper()}] {rd['message']}")
    print(f"  Rule: {rd['rule_id']}")
