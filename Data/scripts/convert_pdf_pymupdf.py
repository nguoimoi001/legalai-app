#!/usr/bin/env python3
"""
Script chuyển đổi PDF sang TXT sử dụng PyMuPDF (fitz)
PyMuPDF có khả năng trích xuất text tốt hơn PyPDF2
"""
import fitz  # PyMuPDF
from pathlib import Path

def convert_pdf_with_pymupdf(pdf_path, txt_path):
    """Chuyển đổi PDF sang text sử dụng PyMuPDF"""
    try:
        print(f"  Đang mở PDF...")
        doc = fitz.open(pdf_path)
        
        print(f"  Số trang: {len(doc)}")
        text_content = []
        
        for page_num in range(len(doc)):
            print(f"    - Đang xử lý trang {page_num + 1}/{len(doc)}...")
            page = doc[page_num]
            
            # Trích xuất text
            text = page.get_text()
            
            if text.strip():
                text_content.append(f"--- Trang {page_num + 1} ---\n{text}")
            else:
                # Nếu không có text, thử trích xuất từ ảnh
                print(f"      ⚠ Trang {page_num + 1} không có text layer, có thể là ảnh scan")
        
        doc.close()
        
        # Lưu kết quả
        if text_content:
            with open(txt_path, 'w', encoding='utf-8') as f:
                f.write('\n\n'.join(text_content))
            print(f"  ✓ Đã trích xuất {len(text_content)} trang có text")
            return True
        else:
            print(f"  ✗ Không trích xuất được text - PDF có thể là ảnh scan hoàn toàn")
            return False
            
    except Exception as e:
        print(f"  ✗ Lỗi: {e}")
        return False

def main():
    # Danh sách các file PDF cần chuyển đổi
    pdf_files = [
        'legal_docs/luat_phap_ly_2026/Bo-Luat-Lao-Dong-2019.pdf',
        'legal_docs/luat_phap_ly_2026/Luat-91-2025-QH15-PDPD.pdf'
    ]
    
    output_dir = Path('legal_docs_txt/luat_phap_ly_2026')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n{'='*60}")
    print(f"Chuyển đổi PDF sang TXT sử dụng PyMuPDF")
    print(f"{'='*60}\n")
    
    success_count = 0
    failed_count = 0
    
    for pdf_file in pdf_files:
        pdf_path = Path(pdf_file)
        if not pdf_path.exists():
            print(f"⚠ File không tồn tại: {pdf_file}")
            continue
        
        txt_filename = pdf_path.stem + '.txt'
        txt_path = output_dir / txt_filename
        
        print(f"\nĐang xử lý: {pdf_path.name}")
        print(f"Kích thước: {pdf_path.stat().st_size / (1024*1024):.2f} MB")
        
        if convert_pdf_with_pymupdf(pdf_path, txt_path):
            success_count += 1
            print(f"  ✓ Lưu tại: {txt_path}")
        else:
            failed_count += 1
            print(f"  ✗ Chuyển đổi thất bại")
    
    print(f"\n{'='*60}")
    print(f"TỔNG KẾT")
    print(f"{'='*60}")
    print(f"Thành công: {success_count}")
    print(f"Thất bại: {failed_count}")

if __name__ == '__main__':
    main()
