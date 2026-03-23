#!/usr/bin/env python3
"""
Script chuyển đổi PDF dạng ảnh (scanned) sang TXT sử dụng OCR
Yêu cầu: Tesseract OCR phải được cài đặt trên hệ thống
"""
import os
from pathlib import Path
from pdf2image import convert_from_path
import pytesseract

# Cấu hình đường dẫn Tesseract (Windows)
# Tải Tesseract từ: https://github.com/UB-Mannheim/tesseract/wiki
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def convert_pdf_with_ocr(pdf_path, txt_path):
    """Chuyển đổi PDF dạng ảnh sang text sử dụng OCR"""
    try:
        print(f"  Đang chuyển đổi PDF thành ảnh...")
        # Chuyển PDF thành ảnh
        images = convert_from_path(pdf_path, dpi=300)
        
        print(f"  Đang thực hiện OCR trên {len(images)} trang...")
        text_content = []
        
        for i, image in enumerate(images, 1):
            print(f"    - Xử lý trang {i}/{len(images)}...")
            # OCR với tiếng Việt
            text = pytesseract.image_to_string(image, lang='vie')
            if text.strip():
                text_content.append(f"--- Trang {i} ---\n{text}")
        
        # Lưu kết quả
        if text_content:
            with open(txt_path, 'w', encoding='utf-8') as f:
                f.write('\n\n'.join(text_content))
            return True
        else:
            print(f"  ⚠ Không trích xuất được text từ PDF")
            return False
            
    except FileNotFoundError as e:
        print(f"  ✗ Lỗi: Tesseract OCR chưa được cài đặt hoặc đường dẫn không đúng")
        print(f"  Tải Tesseract từ: https://github.com/UB-Mannheim/tesseract/wiki")
        return False
    except Exception as e:
        print(f"  ✗ Lỗi: {e}")
        return False

def main():
    # Danh sách các file PDF cần OCR
    pdf_files = [
        'legal_docs/luat_phap_ly_2026/Bo-Luat-Lao-Dong-2019.pdf',
        'legal_docs/luat_phap_ly_2026/Luat-91-2025-QH15-PDPD.pdf'
    ]
    
    output_dir = Path('legal_docs_txt/luat_phap_ly_2026')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n{'='*60}")
    print(f"Chuyển đổi PDF dạng ảnh sang TXT sử dụng OCR")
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
        
        if convert_pdf_with_ocr(pdf_path, txt_path):
            success_count += 1
            print(f"  ✓ Chuyển đổi thành công: {txt_path}")
        else:
            failed_count += 1
            print(f"  ✗ Chuyển đổi thất bại")
    
    print(f"\n{'='*60}")
    print(f"TỔNG KẾT")
    print(f"{'='*60}")
    print(f"Thành công: {success_count}")
    print(f"Thất bại: {failed_count}")
    print(f"\nLưu ý: OCR có thể mất nhiều thời gian với file PDF lớn")

if __name__ == '__main__':
    main()
