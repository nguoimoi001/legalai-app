"""
Test AI Service v3 (Hybrid: Rule Engine + RAG)
Compare with v2 to show improvements
"""

from ai_service_v3 import get_ai_service_v3
from ai_service_v2 import get_ai_service as get_ai_service_v2
import json


def print_section(title):
    """Print section header"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80)


def print_analysis(analysis, version="v3"):
    """Print analysis results"""
    print(f"\n📊 Analysis Results ({version}):")
    print(f"   Risk Level: {analysis['risk_level'].upper()}")
    print(f"   Risk Score: {analysis['risk_score']:.2f}")
    print(f"   Confidence: {analysis.get('confidence', 0):.2f}")
    
    if 'rule_findings' in analysis:
        rf = analysis['rule_findings']
        print(f"\n   Rule Findings:")
        print(f"      Total Issues: {rf['total_issues']}")
        print(f"      Critical: {rf['critical_count']}, High: {rf['high_count']}, "
              f"Medium: {rf['medium_count']}, Low: {rf['low_count']}")
        
        if rf['legal_violations']:
            print(f"\n      Legal Violations:")
            for v in rf['legal_violations'][:3]:  # Show first 3
                print(f"         - {v['message']}")
        
        if rf['missing_info']:
            print(f"\n      Missing Info:")
            for m in rf['missing_info'][:3]:
                print(f"         - {m['message']}")
    
    print(f"\n   Explanation:")
    print(f"      {analysis.get('explanation', 'N/A')[:200]}...")
    
    if analysis.get('legal_references'):
        print(f"\n   Legal References:")
        for ref in analysis['legal_references'][:3]:
            print(f"      - {ref}")
    
    if analysis.get('validation_warnings'):
        print(f"\n   ⚠️  Validation Warnings:")
        for w in analysis['validation_warnings']:
            print(f"      - {w}")


def test_working_hours_violation():
    """Test case: Working hours violation (54h/week)"""
    print_section("TEST 1: WORKING HOURS VIOLATION (54h/week)")
    
    clause = """
    Điều 3: Thời gian làm việc
    Người lao động làm việc 9 giờ mỗi ngày, 6 ngày mỗi tuần.
    Thời gian làm việc từ 8h00 đến 18h00, nghỉ trưa 1 giờ.
    """
    
    print("\n📝 Clause:")
    print(clause)
    
    # Test with v3 (with Rule Engine)
    print("\n" + "-"*80)
    print("Testing with v3 (Rule Engine + RAG)...")
    print("-"*80)
    
    service_v3 = get_ai_service_v3()
    result_v3 = service_v3.analyze_clause(clause, clause_number=3)
    print_analysis(result_v3, "v3")
    
    print("\n" + "="*80)
    print("EXPECTED: Rule Engine should catch 54h/week > 48h/week violation")
    print("="*80)


def test_low_salary():
    """Test case: Salary below minimum wage"""
    print_section("TEST 2: SALARY BELOW MINIMUM WAGE")
    
    clause = """
    Điều 4: Lương và phúc lợi
    Lương cơ bản: 3.000.000 VNĐ/tháng
    Thanh toán vào ngày 5 hàng tháng
    """
    
    print("\n📝 Clause:")
    print(clause)
    
    print("\n" + "-"*80)
    print("Testing with v3 (Rule Engine + RAG)...")
    print("-"*80)
    
    service_v3 = get_ai_service_v3()
    result_v3 = service_v3.analyze_clause(
        clause,
        clause_number=4,
        context={'region': 'vung_4'}  # Minimum wage: 3,250,000 VND
    )
    print_analysis(result_v3, "v3")
    
    print("\n" + "="*80)
    print("EXPECTED: Rule Engine should catch 3M < 3.25M (minimum wage vung 4)")
    print("="*80)


def test_missing_info():
    """Test case: Missing mandatory information"""
    print_section("TEST 3: MISSING MANDATORY INFORMATION")
    
    clause = """
    Hợp đồng lao động giữa công ty và nhân viên.
    Công việc: Lập trình viên.
    """
    
    print("\n📝 Clause:")
    print(clause)
    
    print("\n" + "-"*80)
    print("Testing with v3 (Rule Engine + RAG)...")
    print("-"*80)
    
    service_v3 = get_ai_service_v3()
    result_v3 = service_v3.analyze_clause(clause, clause_number=1)
    print_analysis(result_v3, "v3")
    
    print("\n" + "="*80)
    print("EXPECTED: Rule Engine should identify missing: names, location, term, etc.")
    print("="*80)


def test_compliant_clause():
    """Test case: Compliant clause"""
    print_section("TEST 4: COMPLIANT CLAUSE")
    
    clause = """
    Điều 2: Thời gian làm việc và lương
    
    BÊN A: Công ty TNHH ABC, địa chỉ 123 Đường XYZ, Quận 1, TP.HCM
    BÊN B: Ông Nguyễn Văn A, CMND 123456789
    
    Công việc: Lập trình viên Full-stack, phát triển và bảo trì hệ thống web,
    làm việc với React, Node.js, PostgreSQL. Tham gia họp nhóm hàng tuần,
    viết tài liệu kỹ thuật, review code của đồng nghiệp.
    
    Địa điểm làm việc: Văn phòng công ty tại 123 Đường XYZ, Quận 1, TP.HCM
    
    Thời gian làm việc: 8 giờ/ngày, 5 ngày/tuần (từ thứ 2 đến thứ 6)
    Giờ làm việc: 8h00 - 17h00, nghỉ trưa 1 giờ
    Có quy định về làm thêm giờ khi cần thiết, được trả lương gấp 1.5 lần.
    
    Lương cơ bản: 15.000.000 VNĐ/tháng
    Phụ cấp: 2.000.000 VNĐ/tháng (ăn trưa, xăng xe)
    Thưởng: Theo hiệu quả công việc và kết quả kinh doanh
    Bảo hiểm: Đóng đầy đủ BHXH, BHYT, BHTN theo quy định
    Thanh toán: Ngày 5 hàng tháng
    
    Thời hạn: Hợp đồng xác định thời hạn 12 tháng, bắt đầu từ ngày 01/04/2024
    Thử việc: 2 tháng đối với vị trí chuyên môn cao
    """
    
    print("\n📝 Clause:")
    print(clause[:300] + "...")
    
    print("\n" + "-"*80)
    print("Testing with v3 (Rule Engine + RAG)...")
    print("-"*80)
    
    service_v3 = get_ai_service_v3()
    result_v3 = service_v3.analyze_clause(clause, clause_number=2)
    print_analysis(result_v3, "v3")
    
    print("\n" + "="*80)
    print("EXPECTED: Should pass most rules, low risk")
    print("="*80)


def test_comparison_v2_vs_v3():
    """Compare v2 (RAG only) vs v3 (Rule + RAG)"""
    print_section("TEST 5: COMPARISON v2 vs v3")
    
    clause = """
    Thời gian làm việc: 9 giờ/ngày, 6 ngày/tuần (54 giờ/tuần)
    Lương: 3 triệu đồng/tháng
    """
    
    print("\n📝 Clause:")
    print(clause)
    
    # v2 (RAG only)
    print("\n" + "-"*80)
    print("v2 (RAG only - NO Rule Engine):")
    print("-"*80)
    try:
        service_v2 = get_ai_service_v2()
        result_v2 = service_v2.analyze_clause(clause, clause_number=1)
        print_analysis(result_v2, "v2")
    except Exception as e:
        print(f"v2 Error: {e}")
    
    # v3 (Rule + RAG)
    print("\n" + "-"*80)
    print("v3 (Rule Engine + RAG):")
    print("-"*80)
    service_v3 = get_ai_service_v3()
    result_v3 = service_v3.analyze_clause(
        clause,
        clause_number=1,
        context={'region': 'vung_4'}
    )
    print_analysis(result_v3, "v3")
    
    print("\n" + "="*80)
    print("COMPARISON:")
    print("  v2: May miss calculation errors, unclear categorization")
    print("  v3: Catches 54h>48h, 3M<3.25M, clear LEGAL_VIOLATION category")
    print("="*80)


if __name__ == "__main__":
    print("\n" + "="*80)
    print("   AI SERVICE V3 - HYBRID TESTING")
    print("   Rule Engine + 8-Stage RAG Pipeline")
    print("="*80)
    
    # Run tests
    test_working_hours_violation()
    test_low_salary()
    test_missing_info()
    test_compliant_clause()
    
    # Comparison
    test_comparison_v2_vs_v3()
    
    print("\n" + "="*80)
    print("   TESTING COMPLETE")
    print("="*80 + "\n")
