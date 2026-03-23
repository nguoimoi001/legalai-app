#!/usr/bin/env python3
"""
Script chuyển đổi các file Word (.doc, .docx) và PDF trong legal_docs sang định dạng TXT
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
    """Chuyển đổi file .pdf sang .txt sử dụng nhiều phương pháp"""
    try:
        # Thử phương pháp 1: PyPDF2
        import PyPDF2
        text_content = []
        with open(pdf_path, 'rb') as pdf_file:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            for page in pdf_reader.pages:
                text = page.extract_text()
                if text and text.strip():
                    text_content.append(text)
        
        # Nếu có nội dung, lưu file
        if text_content:
            with open(txt_path, 'w', encoding='utf-8') as txt_file:
                txt_file.write('\n'.join(text_content))
            return True
        
        # Nếu không có nội dung, thử phương pháp 2: pdfplumber
        print(f"  ⚠ PyPDF2 không trích xuất được text, thử pdfplumber...")
        try:
            import pdfplumber
            text_content = []
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text and text.strip():
                        text_content.append(text)
            
            if text_content:
                with open(txt_path, 'w', encoding='utf-8') as txt_file:
                    txt_file.write('\n'.join(text_content))
                return True
            else:
                print(f"  ⚠ PDF có thể là ảnh scan, cần OCR để trích xuất text")
                return False
        except ImportError:
            print(f"  ⚠ Cần cài đặt pdfplumber: pip install pdfplumber")
            return False
            
    except Exception as e:
        print(f"Lỗi khi chuyển đổi {pdf_path}: {e}")
        return False

def main():
    # Thư mục nguồn và đích
    legal_docs_dir = Path('legal_docs')
    output_dir = Path('legal_docs_txt')
    
    # Tạo thư mục đích nếu chưa tồn tại
    output_dir.mkdir(exist_ok=True)
    
    total_files = 0
    converted_files = 0
    failed_files = []
    
    print(f"\n{'='*60}")
    print(f"Đang chuyển đổi các file trong legal_docs")
    print(f"{'='*60}\n")
    
    # Duyệt qua tất cả các thư mục con và file
    for root, dirs, files in os.walk(legal_docs_dir):
        # Tạo cấu trúc thư mục tương ứng trong output
        relative_path = Path(root).relative_to(legal_docs_dir)
        output_subdir = output_dir / relative_path
        output_subdir.mkdir(parents=True, exist_ok=True)
        
        for file_name in files:
            file_path = Path(root) / file_name
            file_ext = file_path.suffix.lower()
            
            # Bỏ qua file không phải doc/docx/pdf
            if file_ext not in ['.doc', '.docx', '.pdf']:
                continue
            
            total_files += 1
            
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
