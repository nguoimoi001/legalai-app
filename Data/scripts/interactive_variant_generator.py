#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script tương tác - Nhập clause và tạo 10 biến thể với phân tích pháp lý
"""

import json
from generate_legal_variants import LegalClauseVariantGenerator

def print_header():
    """In header"""
    print("\n" + "="*80)
    print("🏛️  CHUYÊN GIA PHÁP LÝ VIỆT NAM - TẠO BIẾN THỂ CLAUSE HỢP ĐỒNG LAO ĐỘNG")
    print("="*80)
    print("\n📚 Tham chiếu pháp luật:")
    print("   • Bộ luật Lao động 2019")
    print("   • Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15")
    print("   • Nghị định 356/2025/NĐ-CP")
    print("\n" + "="*80)

def print_variants(variants):
    """In các biến thể ra màn hình"""
    print("\n" + "="*80)
    print("📊 KẾT QUẢ: 10 BIẾN THỂ CLAUSE")
    print("="*80)
    
    # Nhóm theo risk
    valid = [v for v in variants if v['risk'] == '✅']
    risky = [v for v in variants if v['risk'] == '⚠']
    invalid = [v for v in variants if v['risk'] == '❌']
    
    # In hợp lệ
    print(f"\n✅ HỢP LỆ ({len(valid)} biến thể):")
    print("-"*80)
    for v in valid:
        print(f"\n[{v['variant_id']}] {v['clause_text']}")
        print(f"    📖 Căn cứ: {v['legal_basis']}")
        print(f"    💡 {v['explanation']}")
    
    # In có rủi ro
    print(f"\n⚠️  CÓ RỦI RO ({len(risky)} biến thể):")
    print("-"*80)
    for v in risky:
        print(f"\n[{v['variant_id']}] {v['clause_text']}")
        print(f"    📖 Căn cứ: {v['legal_basis']}")
        print(f"    ⚠️  {v['explanation']}")
    
    # In vi phạm
    print(f"\n❌ VI PHẠM ({len(invalid)} biến thể):")
    print("-"*80)
    for v in invalid:
        print(f"\n[{v['variant_id']}] {v['clause_text']}")
        print(f"    📖 Căn cứ: {v['legal_basis']}")
        print(f"    ❌ {v['explanation']}")
    
    print("\n" + "="*80)

def main():
    """Hàm main tương tác"""
    print_header()
    
    generator = LegalClauseVariantGenerator()
    
    print("\n📝 NHẬP CLAUSE GỐC:")
    print("   (Ví dụ: 'Thời gian thử việc là 45 ngày. Lương thử việc 85%.')")
    print("   (Hoặc nhấn Enter để dùng ví dụ mặc định)")
    print("-"*80)
    
    clause_input = input("Clause gốc: ").strip()
    
    # Nếu không nhập, dùng ví dụ mặc định
    if not clause_input:
        clause_input = "Thời gian thử việc là 45 ngày. Trong thời gian thử việc, người lao động được hưởng 85% lương."
        print(f"\n→ Sử dụng ví dụ mặc định: {clause_input}")
    
    print("\n🔍 CHỌN LOẠI CLAUSE:")
    print("   1. Thử việc")
    print("   2. Tiền lương")
    print("   3. PDPD (Bảo vệ dữ liệu cá nhân)")
    print("   4. Thời giờ làm việc")
    print("   5. Tự động nhận dạng")
    print("-"*80)
    
    choice = input("Chọn (1-5, mặc định 5): ").strip()
    
    clause_type_map = {
        '1': 'thu_viec',
        '2': 'luong',
        '3': 'pdpd',
        '4': 'thoi_gio',
        '5': None
    }
    
    clause_type = clause_type_map.get(choice, None)
    
    print("\n⏳ Đang phân tích và tạo 10 biến thể...")
    
    # Tạo biến thể
    variants = generator.generate_variants_from_clause(clause_input, clause_type)
    
    # In kết quả
    print_variants(variants)
    
    # Lưu file
    print("\n💾 LƯU KẾT QUẢ:")
    save_choice = input("Lưu vào file JSON? (y/n, mặc định y): ").strip().lower()
    
    if save_choice != 'n':
        filename = input("Tên file (mặc định: variants_output.json): ").strip()
        if not filename:
            filename = "variants_output.json"
        
        if not filename.endswith('.json'):
            filename += '.json'
        
        generator.save_to_json(variants, filename)
        print(f"\n✅ Đã lưu vào {filename}")
    
    print("\n" + "="*80)
    print("✨ HOÀN THÀNH!")
    print("="*80)
    print("\n💡 Gợi ý sử dụng:")
    print("   • Import JSON vào dataset AI/ML")
    print("   • Dùng làm tài liệu training cho chatbot pháp lý")
    print("   • Kiểm tra compliance hợp đồng hiện tại")
    print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Đã hủy bởi người dùng.")
    except Exception as e:
        print(f"\n\n❌ Lỗi: {e}")
