#!/usr/bin/env python3
"""
Script chuyển đổi các file Word (.doc, .docx) và PDF sang định dạng TXT
"""
import os
from pathlib import Path
from docx import Document
import win32com.client
import pythoncom

def convert_docx_to_txt(docx_path, txt_path):
    """Chuyển đổi file .docx sang .txt"""
    try:
        doc = Document(docx_path)
        with open(txt_path, 'w', encoding='utf-8') as f:
            for para in doc.paragraphs:
                f.write(para.text + '\n')
        return True
    except Exception as e:
        print(f"Lỗi khi chuyển đổi {docx_path}: {e}")
        return False

def convert_doc_to_txt(doc_path, txt_path):
    """Chuyển đổi file .doc sang .txt sử dụng win32com (MS Word COM)"""
    try:
        pythoncom.CoInitialize()
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        
        # Mở file .doc
        doc_path_abs = str(Path(doc_path).absolute())
        doc = word.Documents.Open(doc_path_abs)
        
        # Lưu dưới dạng text
        txt_path_abs = str(Path(txt_path).absolute())
        doc.SaveAs(txt_path_abs, FileFormat=2)  # 2 = wdFormatText
        
        # Đóng document và Word
        doc.Close()
        word.Quit()
        pythoncom.CoUninitialize()
        
        return True
    except Exception as e:
        print(f"Lỗi khi chuyển đổi {doc_path}: {e}")
        try:
            word.Quit()
            pythoncom.CoUninitialize()
        except:
            pass
        return False

def convert_pdf_to_txt(pdf_path, txt_path):
    """Chuyển đổi file .pdf sang .txt"""
    try:
        import PyPDF2
        with open(pdf_path, 'rb') as pdf_file:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            with open(txt_path, 'w', encoding='utf-8') as txt_file:
                for page in pdf_reader.pages:
                    txt_file.write(page.extract_text() + '\n')
        return True
    except Exception as e:
        print(f"Lỗi khi chuyển đổi {pdf_path}: {e}")
        return False

def main():
    # Thư mục nguồn và đích
    datasets_dir = Path('datasets')
    output_dir = Path('datasets_txt')
    
    # Tạo thư mục đích nếu chưa tồn tại
    output_dir.mkdir(exist_ok=True)
    
    # Danh sách các thư mục con cần xử lý
    subdirs = [
        'hop_dong_bien_the',
        'hop_dong_mau_da_nguon',
        'hop_dong_mau_thuvienphapluat'
    ]
    
    total_files = 0
    converted_files = 0
    failed_files = []
    
    for subdir in subdirs:
        source_path = datasets_dir / subdir
        if not source_path.exists():
            print(f"Thư mục {source_path} không tồn tại, bỏ qua...")
            continue
        
        # Tạo thư mục con tương ứng trong output
        output_subdir = output_dir / subdir
        output_subdir.mkdir(exist_ok=True)
        
        print(f"\n{'='*60}")
        print(f"Đang xử lý thư mục: {subdir}")
        print(f"{'='*60}")
        
        # Duyệt qua tất cả các file trong thư mục
        for file_path in source_path.iterdir():
            if not file_path.is_file():
                continue
            
            total_files += 1
            file_ext = file_path.suffix.lower()
            
            # Tạo tên file txt tương ứng
            txt_filename = file_path.stem + '.txt'
            txt_path = output_subdir / txt_filename
            
            print(f"Đang chuyển đổi: {file_path.name} -> {txt_filename}")
            
            success = False
            if file_ext == '.docx':
                success = convert_docx_to_txt(file_path, txt_path)
            elif file_ext == '.doc':
                success = convert_doc_to_txt(file_path, txt_path)
            elif file_ext == '.pdf':
                success = convert_pdf_to_txt(file_path, txt_path)
            else:
                print(f"  ⚠ Bỏ qua file không hỗ trợ: {file_path.name}")
                continue
            
            if success:
                converted_files += 1
                print(f"  ✓ Chuyển đổi thành công")
            else:
                failed_files.append(str(file_path))
                print(f"  ✗ Chuyển đổi thất bại")
    
    # Tổng kết
    print(f"\n{'='*60}")
    print(f"TỔNG KẾT")
    print(f"{'='*60}")
    print(f"Tổng số file: {total_files}")
    print(f"Chuyển đổi thành công: {converted_files}")
    print(f"Chuyển đổi thất bại: {len(failed_files)}")
    
    if failed_files:
        print(f"\nDanh sách file thất bại:")
        for f in failed_files:
            print(f"  - {f}")
    
    print(f"\nKết quả được lưu tại: {output_dir.absolute()}")

if __name__ == '__main__':
    main()
