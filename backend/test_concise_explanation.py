"""
Test concise explanation formatting
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

from rules import RuleEngine

engine = RuleEngine()

# Test with problematic clause
test_clause = """
LƯƠNG VÀ CHẾ ĐỘ
Lương cơ bản: Theo quyết định của Công ty tại từng thời điểm.
Phụ cấp: Có thể có hoặc không tùy tình hình kinh doanh.
Hình thức trả lương: Tiền mặt hoặc chuyển khoản hoặc hình thức khác do Công ty quyết định.
Thời gian trả lương: Không cố định, tùy theo tình hình tài chính của Công ty.
"""

print("="*60)
print("Testing Concise Rule Context Formatting")
print("="*60)

results = engine.check_clause(test_clause, {})
filtered = [r for r in results if r.category.value != 'missing_info']

print(f"\nFound {len(filtered)} issues")

# Simulate the _format_rule_context method
from ai_service_v3 import LegalAIServiceV3

service = LegalAIServiceV3()
rule_context = service._format_rule_context(filtered)

print("\n" + "="*60)
print("FORMATTED RULE CONTEXT (for LLM):")
print("="*60)
print(rule_context)

print("\n" + "="*60)
print("COMPARISON:")
print("="*60)
print(f"Before: Would list all {len(filtered)} issues with details")
print(f"After: Concise summary with grouping")
