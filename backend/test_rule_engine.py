"""
Test Rule Engine with sample contract clauses
"""

from rules.rule_engine import RuleEngine
import json


def print_section(title):
    """Print section header"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80)


def print_results(results):
    """Print rule check results"""
    if not results:
        print("✅ Không có vấn đề")
        return
    
    for result in results:
        result_dict = result.to_dict() if hasattr(result, 'to_dict') else result
        icon = "❌" if not result_dict['passed'] else "⚠️"
        print(f"\n{icon} [{result_dict['severity'].upper()}] {result_dict['rule_name']}")
        print(f"   ID: {result_dict['rule_id']}")
        print(f"   Loại: {result_dict['category']}")
        print(f"   Thông báo: {result_dict['message']}")
        if result_dict.get('legal_reference'):
            print(f"   Căn cứ: {result_dict['legal_reference']}")
        if result_dict.get('recommendation'):
            print(f"   Khuyến nghị: {result_dict['recommendation']}")
        if result_dict.get('details'):
            print(f"   Chi tiết: {json.dumps(result_dict['details'], ensure_ascii=False, indent=6)}")


def test_working_hours():
    """Test working hours rules"""
    print_section("TEST 1: KIỂM TRA GIỜ LÀM VIỆC")
    
    engine = RuleEngine()
    
    # Test case 1: Vi phạm giờ làm việc
    print("\n📋 Test Case 1.1: Giờ làm việc vượt quá 48h/tuần")
    clause1 = """
    Thời gian làm việc: 9 giờ/ngày, 6 ngày/tuần.
    Nhân viên làm việc từ 8h00 đến 18h00 hàng ngày.
    """
    results1 = engine.check_clause(clause1)
    print_results(results1)
    
    # Test case 2: Giờ làm việc hợp lệ
    print("\n📋 Test Case 1.2: Giờ làm việc hợp lệ")
    clause2 = """
    Thời gian làm việc: 8 giờ/ngày, 5 ngày/tuần.
    Nhân viên làm việc từ 8h00 đến 17h00, nghỉ trưa 1 giờ.
    Có quy định về làm thêm giờ khi cần thiết.
    """
    results2 = engine.check_clause(clause2)
    print_results(results2)


def test_salary():
    """Test salary rules"""
    print_section("TEST 2: KIỂM TRA LƯƠNG")
    
    engine = RuleEngine()
    
    # Test case 1: Lương thấp hơn tối thiểu
    print("\n📋 Test Case 2.1: Lương thấp hơn mức tối thiểu")
    clause1 = """
    Lương cơ bản: 3.000.000 VNĐ/tháng.
    Thanh toán vào ngày 5 hàng tháng.
    """
    results1 = engine.check_clause(clause1, context={'region': 'vung_4'})
    print_results(results1)
    
    # Test case 2: Lương hợp lệ
    print("\n📋 Test Case 2.2: Lương hợp lệ với đầy đủ thành phần")
    clause2 = """
    Lương cơ bản: 15 triệu VNĐ/tháng.
    Phụ cấp: 2 triệu VNĐ/tháng (ăn trưa, xăng xe).
    Thưởng: Theo hiệu quả công việc và kết quả kinh doanh.
    Bảo hiểm: Đóng đầy đủ BHXH, BHYT, BHTN theo quy định.
    Thanh toán vào ngày 5 hàng tháng.
    """
    results2 = engine.check_clause(clause2)
    print_results(results2)


def test_mandatory_fields():
    """Test mandatory fields rules"""
    print_section("TEST 3: KIỂM TRA TRƯỜNG BẮT BUỘC")
    
    engine = RuleEngine()
    
    # Test case 1: Thiếu nhiều thông tin
    print("\n📋 Test Case 3.1: Thiếu nhiều thông tin bắt buộc")
    clause1 = """
    Hợp đồng lao động giữa công ty và nhân viên.
    Làm việc tại văn phòng.
    """
    results1 = engine.check_clause(clause1)
    print_results(results1)
    
    # Test case 2: Đầy đủ thông tin
    print("\n📋 Test Case 3.2: Đầy đủ thông tin bắt buộc")
    clause2 = """
    BÊN A (Người sử dụng lao động): Công ty TNHH ABC
    Địa chỉ: 123 Đường XYZ, Quận 1, TP.HCM
    
    BÊN B (Người lao động): Ông/Bà Nguyễn Văn A
    CMND: 123456789
    Địa chỉ: 456 Đường DEF, Quận 2, TP.HCM
    
    Công việc: Lập trình viên Full-stack, phát triển và bảo trì hệ thống web,
    làm việc với React, Node.js, PostgreSQL. Tham gia họp nhóm hàng tuần,
    viết tài liệu kỹ thuật, review code của đồng nghiệp.
    
    Địa điểm làm việc: Văn phòng công ty tại 123 Đường XYZ, Quận 1, TP.HCM
    
    Thời hạn: Hợp đồng xác định thời hạn 12 tháng, bắt đầu từ ngày 01/04/2024.
    
    Thử việc: 2 tháng đối với vị trí chuyên môn cao.
    """
    results2 = engine.check_clause(clause2)
    print_results(results2)


def test_probation():
    """Test probation period rules"""
    print_section("TEST 4: KIỂM TRA THỜI GIAN THỬ VIỆC")
    
    engine = RuleEngine()
    
    # Test case 1: Thử việc quá dài
    print("\n📋 Test Case 4.1: Thời gian thử việc vượt quá quy định")
    clause1 = """
    Thời gian thử việc: 7 tháng (210 ngày).
    Lương thử việc: 85% lương chính thức.
    """
    results1 = engine.check_clause(clause1)
    print_results(results1)
    
    # Test case 2: Thử việc hợp lệ
    print("\n📋 Test Case 4.2: Thời gian thử việc hợp lệ")
    clause2 = """
    Thời gian thử việc: 2 tháng đối với vị trí chuyên môn cao.
    Lương thử việc: 85% lương chính thức.
    """
    results2 = engine.check_clause(clause2)
    print_results(results2)


def test_full_contract():
    """Test with a full contract"""
    print_section("TEST 5: KIỂM TRA HỢP ĐỒNG ĐẦY ĐỦ")
    
    engine = RuleEngine()
    
    contract = """
    HỢP ĐỒNG LAO ĐỘNG
    
    BÊN A: Công ty TNHH Công nghệ ABC
    BÊN B: Ông Nguyễn Văn A
    
    Điều 1: Công việc
    Lập trình viên, phát triển phần mềm web.
    
    Điều 2: Thời gian làm việc
    9 giờ/ngày, 6 ngày/tuần (54 giờ/tuần).
    
    Điều 3: Lương
    Lương: 3 triệu đồng/tháng.
    
    Điều 4: Thử việc
    Thời gian thử việc: 8 tháng.
    """
    
    print("\n📋 Phân tích hợp đồng:")
    summary = engine.check_full_contract(contract, context={'region': 'vung_4'})
    
    print(f"\n📊 TỔNG KẾT:")
    print(f"   Tổng số vấn đề: {summary['total_issues']}")
    print(f"\n   Theo mức độ:")
    for severity, count in summary['by_severity'].items():
        if count > 0:
            print(f"      - {severity.upper()}: {count}")
    
    print(f"\n   Theo loại:")
    for category, count in summary['by_category'].items():
        if count > 0:
            print(f"      - {category}: {count}")
    
    if summary['critical_issues']:
        print(f"\n   ⚠️  VẤN ĐỀ NGHIÊM TRỌNG:")
        for issue in summary['critical_issues']:
            print(f"      - {issue['message']}")
    
    if summary['high_issues']:
        print(f"\n   ⚠️  VẤN ĐỀ RỦI RO CAO:")
        for issue in summary['high_issues']:
            print(f"      - {issue['message']}")


def test_rules_summary():
    """Show summary of all rules"""
    print_section("DANH SÁCH TẤT CẢ RULES")
    
    engine = RuleEngine()
    summary = engine.get_rules_summary()
    
    print(f"\n📊 Tổng số rules: {summary['total_rules']}")
    print(f"\n   Theo loại:")
    for rule_type, count in summary['by_type'].items():
        print(f"      - {rule_type}: {count}")
    
    print(f"\n📋 Chi tiết các rules:")
    for rule in summary['rules']:
        print(f"\n   [{rule['id']}] {rule['name']}")
        print(f"      Loại: {rule['type']} | Mức độ: {rule['severity']} | Danh mục: {rule['category']}")
        print(f"      Mô tả: {rule['description']}")


if __name__ == "__main__":
    print("\n" + "🚀 "*40)
    print("   RULE ENGINE - DEMO & TESTING")
    print("🚀 "*40)
    
    # Show all rules
    test_rules_summary()
    
    # Run tests
    test_working_hours()
    test_salary()
    test_mandatory_fields()
    test_probation()
    test_full_contract()
    
    print("\n" + "✅ "*40)
    print("   HOÀN THÀNH TESTING")
    print("✅ "*40 + "\n")
