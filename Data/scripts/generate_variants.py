#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script tạo biến thể từ mẫu hợp đồng gốc
Tạo 100-300 file từ 10-20 mẫu gốc bằng cách thay đổi thông tin
"""

import os
import random
import logging
from pathlib import Path
from docx import Document
from docx.shared import Pt
import copy

# Cấu hình logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('generate_variants_log.txt', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class ContractVariantGenerator:
    def __init__(self, source_folder='hop_dong_mau_da_nguon', output_folder='hop_dong_bien_the'):
        self.source_folder = source_folder
        self.output_folder = output_folder
        Path(self.output_folder).mkdir(parents=True, exist_ok=True)
        
        # Dữ liệu để tạo biến thể
        self.company_names = [
            "Công ty TNHH ABC", "Công ty Cổ phần XYZ", "Công ty TNHH MTV DEF",
            "Công ty Cổ phần Công nghệ GHI", "Công ty TNHH Thương mại JKL",
            "Công ty Cổ phần Sản xuất MNO", "Công ty TNHH Dịch vụ PQR",
            "Công ty Cổ phần Đầu tư STU", "Công ty TNHH Xây dựng VWX",
            "Công ty Cổ phần Phát triển YZ", "Công ty TNHH An Phát",
            "Công ty Cổ phần Hòa Bình", "Công ty TNHH Thành Công",
            "Công ty Cổ phần Tiến Phát", "Công ty TNHH Minh Anh"
        ]
        
        self.employee_names = [
            ("Nguyễn Văn", "A", "Nam"), ("Trần Thị", "B", "Nữ"),
            ("Lê Văn", "C", "Nam"), ("Phạm Thị", "D", "Nữ"),
            ("Hoàng Văn", "E", "Nam"), ("Vũ Thị", "F", "Nữ"),
            ("Đặng Văn", "G", "Nam"), ("Bùi Thị", "H", "Nữ"),
            ("Đỗ Văn", "I", "Nam"), ("Ngô Thị", "K", "Nữ"),
            ("Dương Văn", "L", "Nam"), ("Đinh Thị", "M", "Nữ"),
            ("Võ Văn", "N", "Nam"), ("Lý Thị", "O", "Nữ"),
            ("Phan Văn", "P", "Nam"), ("Mai Thị", "Q", "Nữ")
        ]
        
        self.positions = [
            "Nhân viên kinh doanh", "Kỹ sư IT", "Công nhân sản xuất",
            "Nhân viên kế toán", "Nhân viên hành chính", "Kỹ thuật viên",
            "Nhân viên marketing", "Nhân viên bán hàng", "Lập trình viên",
            "Nhân viên nhân sự", "Thư ký", "Trưởng phòng",
            "Giám sát sản xuất", "Nhân viên thiết kế", "Chuyên viên tư vấn"
        ]
        
        self.salaries = [8000000, 9000000, 10000000, 11000000, 12000000, 
                        13000000, 14000000, 15000000, 16000000, 18000000, 20000000]
        
        self.contract_durations = [
            "12 tháng", "24 tháng", "36 tháng", "không xác định thời hạn"
        ]
        
        self.probation_periods = [
            "30 ngày", "60 ngày", "không có thời gian thử việc"
        ]
        
        self.pdpd_clauses = [
            "Người lao động đồng ý cho Công ty xử lý dữ liệu cá nhân theo quy định của Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15.",
            "Công ty cam kết xóa toàn bộ dữ liệu cá nhân của Người lao động trong vòng 30 ngày kể từ ngày chấm dứt hợp đồng.",
            ""  # Không có điều khoản PDPD
        ]
        
        self.generated_count = 0
        self.error_count = 0

    def replace_text_in_paragraph(self, paragraph, replacements):
        """Thay thế text trong paragraph"""
        for old_text, new_text in replacements.items():
            if old_text in paragraph.text:
                # Giữ nguyên format
                for run in paragraph.runs:
                    if old_text in run.text:
                        run.text = run.text.replace(old_text, new_text)
    
    def replace_text_in_table(self, table, replacements):
        """Thay thế text trong table"""
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    self.replace_text_in_paragraph(paragraph, replacements)
    
    def generate_variant(self, source_file, variant_index):
        """Tạo một biến thể từ file gốc"""
        try:
            # Đọc file gốc
            doc = Document(source_file)
            
            # Tạo dữ liệu ngẫu nhiên
            company = random.choice(self.company_names)
            employee = random.choice(self.employee_names)
            employee_full = f"{employee[0]} {employee[1]}"
            gender = employee[2]
            position = random.choice(self.positions)
            salary = random.choice(self.salaries)
            salary_text = f"{salary:,}".replace(",", ".")
            duration = random.choice(self.contract_durations)
            probation = random.choice(self.probation_periods)
            pdpd = random.choice(self.pdpd_clauses)
            
            # Tạo bảng thay thế (các pattern phổ biến)
            replacements = {
                # Công ty
                "Công ty TNHH": company,
                "Công ty Cổ phần": company,
                "CÔNG TY": company.upper(),
                
                # Người lao động
                "Ông/Bà": employee_full,
                "Anh/Chị": employee_full,
                "Người lao động": employee_full,
                
                # Chức vụ
                "Nhân viên": position,
                "Vị trí": position,
                "Chức danh": position,
                
                # Lương (tìm pattern số)
                "10.000.000": salary_text,
                "12.000.000": salary_text,
                "15.000.000": salary_text,
                "8.000.000": salary_text,
                
                # Thời hạn
                "12 tháng": duration,
                "24 tháng": duration,
                "36 tháng": duration,
                
                # Thử việc
                "60 ngày": probation,
                "30 ngày": probation,
            }
            
            # Thay thế trong paragraphs
            for paragraph in doc.paragraphs:
                self.replace_text_in_paragraph(paragraph, replacements)
            
            # Thay thế trong tables
            for table in doc.tables:
                self.replace_text_in_table(table, replacements)
            
            # Thêm điều khoản PDPD nếu có
            if pdpd:
                doc.add_paragraph()
                p = doc.add_paragraph(f"Điều khoản bảo vệ dữ liệu cá nhân: {pdpd}")
                p.style = 'Normal'
            
            # Lưu file
            base_name = os.path.splitext(os.path.basename(source_file))[0]
            output_file = os.path.join(self.output_folder, f"{base_name}_v{variant_index}.docx")
            doc.save(output_file)
            
            self.generated_count += 1
            logging.info(f"✓ Tạo biến thể: {os.path.basename(output_file)}")
            return True
            
        except Exception as e:
            self.error_count += 1
            logging.error(f"✗ Lỗi khi tạo biến thể từ {source_file}: {e}")
            return False
    
    def generate_text_variants(self, source_file, variant_index):
        """Tạo biến thể cho file text/doc không phải docx"""
        try:
            # Đọc file text
            with open(source_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Tạo dữ liệu ngẫu nhiên
            company = random.choice(self.company_names)
            employee = random.choice(self.employee_names)
            employee_full = f"{employee[0]} {employee[1]}"
            position = random.choice(self.positions)
            salary = random.choice(self.salaries)
            salary_text = f"{salary:,}".replace(",", ".")
            duration = random.choice(self.contract_durations)
            probation = random.choice(self.probation_periods)
            
            # Thay thế text đơn giản
            replacements = {
                "Công ty TNHH": company,
                "Công ty Cổ phần": company,
                "Nhân viên": position,
                "10.000.000": salary_text,
                "12.000.000": salary_text,
                "15.000.000": salary_text,
                "12 tháng": duration,
                "60 ngày": probation,
            }
            
            for old, new in replacements.items():
                content = content.replace(old, new)
            
            # Lưu file
            base_name = os.path.splitext(os.path.basename(source_file))[0]
            output_file = os.path.join(self.output_folder, f"{base_name}_v{variant_index}.doc")
            
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            self.generated_count += 1
            logging.info(f"✓ Tạo biến thể text: {os.path.basename(output_file)}")
            return True
            
        except Exception as e:
            self.error_count += 1
            logging.error(f"✗ Lỗi khi tạo biến thể text từ {source_file}: {e}")
            return False

    def run(self, variants_per_file=10, max_total=300):
        """Chạy tạo biến thể"""
        logging.info("="*60)
        logging.info("BẮT ĐẦU TẠO BIẾN THỂ HỢP ĐỒNG")
        logging.info("="*60)
        
        # Lấy danh sách file gốc
        source_files = []
        for ext in ['*.doc', '*.docx']:
            source_files.extend(Path(self.source_folder).glob(ext))
        
        if not source_files:
            logging.error(f"Không tìm thấy file gốc trong {self.source_folder}")
            return
        
        logging.info(f"Tìm thấy {len(source_files)} file gốc")
        logging.info(f"Sẽ tạo {variants_per_file} biến thể cho mỗi file")
        logging.info(f"Tối đa {max_total} file tổng cộng")
        
        # Tạo biến thể
        total_generated = 0
        for source_file in source_files:
            if total_generated >= max_total:
                logging.info(f"\nĐã đạt giới hạn {max_total} file")
                break
            
            logging.info(f"\n--- Xử lý: {source_file.name} ---")
            
            for i in range(1, variants_per_file + 1):
                if total_generated >= max_total:
                    break
                
                # Kiểm tra extension
                if source_file.suffix.lower() == '.docx':
                    self.generate_variant(str(source_file), i)
                else:
                    self.generate_text_variants(str(source_file), i)
                
                total_generated += 1
        
        self.print_summary()
    
    def print_summary(self):
        """Tổng kết"""
        logging.info("\n" + "="*60)
        logging.info("TỔNG KẾT")
        logging.info("="*60)
        logging.info(f"Tổng số biến thể tạo thành công: {self.generated_count}")
        logging.info(f"Tổng số lỗi: {self.error_count}")
        logging.info(f"File được lưu tại: {os.path.abspath(self.output_folder)}")
        logging.info("="*60)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Tạo biến thể hợp đồng lao động')
    parser.add_argument('--source', default='hop_dong_mau_da_nguon', 
                       help='Thư mục chứa file gốc')
    parser.add_argument('--output', default='hop_dong_bien_the',
                       help='Thư mục lưu biến thể')
    parser.add_argument('--variants', type=int, default=10,
                       help='Số biến thể cho mỗi file gốc')
    parser.add_argument('--max', type=int, default=300,
                       help='Tổng số file tối đa')
    
    args = parser.parse_args()
    
    generator = ContractVariantGenerator(args.source, args.output)
    generator.run(variants_per_file=args.variants, max_total=args.max)


if __name__ == "__main__":
    main()
