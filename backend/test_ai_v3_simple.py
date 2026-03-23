"""
Simple test for AI Service v3 (Hybrid: Rule Engine + RAG)
"""

from ai_service_v3 import get_ai_service_v3
import json


def test_violation():
    """Test working hours violation"""
    print("\n" + "="*80)
    print("TEST 1: WORKING HOURS VIOLATION (54h/week)")
    print("="*80)
    
    clause = """
    Thoi gian lam viec: 9 gio/ngay, 6 ngay/tuan.
    Nhan vien lam viec tu 8h00 den 18h00 hang ngay.
    """
    
    print("\nClause:", clause)
    
    print("\nTesting with v3 (Rule Engine + RAG)...")
    
    service = get_ai_service_v3()
    result = service.analyze_clause(clause, clause_number=1)
    
    print("\n" + "-"*80)
    print("RESULTS:")
    print("-"*80)
    print(f"Risk Level: {result['risk_level'].upper()}")
    print(f"Risk Score: {result['risk_score']:.2f}")
    print(f"Confidence: {result.get('confidence', 0):.2f}")
    
    if 'rule_findings' in result:
        rf = result['rule_findings']
        print(f"\nRule Findings:")
        print(f"  Total Issues: {rf['total_issues']}")
        print(f"  Critical: {rf['critical_count']}, High: {rf['high_count']}")
        
        if rf['legal_violations']:
            print(f"\n  Legal Violations:")
            for v in rf['legal_violations'][:2]:
                print(f"    - {v['message']}")
    
    print(f"\nExplanation: {result.get('explanation', 'N/A')[:150]}...")
    
    print("\n" + "="*80)
    print("EXPECTED: Should catch 54h/week > 48h/week")
    print("="*80)


def test_low_salary():
    """Test salary below minimum"""
    print("\n" + "="*80)
    print("TEST 2: SALARY BELOW MINIMUM WAGE")
    print("="*80)
    
    clause = """
    Luong co ban: 3.000.000 VND/thang
    Thanh toan vao ngay 5 hang thang
    """
    
    print("\nClause:", clause)
    
    print("\nTesting with v3...")
    
    service = get_ai_service_v3()
    result = service.analyze_clause(
        clause,
        clause_number=2,
        context={'region': 'vung_4'}
    )
    
    print("\n" + "-"*80)
    print("RESULTS:")
    print("-"*80)
    print(f"Risk Level: {result['risk_level'].upper()}")
    print(f"Risk Score: {result['risk_score']:.2f}")
    
    if 'rule_findings' in result:
        rf = result['rule_findings']
        print(f"\nRule Findings:")
        print(f"  Total Issues: {rf['total_issues']}")
        print(f"  Critical: {rf['critical_count']}")
        
        if rf['legal_violations']:
            print(f"\n  Legal Violations:")
            for v in rf['legal_violations'][:2]:
                print(f"    - {v['message']}")
    
    print("\n" + "="*80)
    print("EXPECTED: Should catch 3M < 3.25M (minimum wage)")
    print("="*80)


if __name__ == "__main__":
    print("\n" + "="*80)
    print("AI SERVICE V3 - HYBRID TESTING")
    print("Rule Engine + 8-Stage RAG Pipeline")
    print("="*80)
    
    test_violation()
    test_low_salary()
    
    print("\n" + "="*80)
    print("TESTING COMPLETE")
    print("="*80 + "\n")
