#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script chạy toàn bộ quy trình: Tải mẫu gốc -> Tạo biến thể
"""

import subprocess
import sys
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def run_script(script_name, description):
    """Chạy một script Python"""
    logging.info(f"\n{'='*60}")
    logging.info(f"BƯỚC: {description}")
    logging.info(f"{'='*60}\n")
    
    try:
        result = subprocess.run([sys.executable, script_name], 
                              capture_output=False, 
                              text=True)
        if result.returncode == 0:
            logging.info(f"✓ Hoàn thành: {description}")
            return True
        else:
            logging.error(f"✗ Lỗi khi chạy: {description}")
            return False
    except Exception as e:
        logging.error(f"✗ Lỗi: {e}")
        return False

def main():
    logging.info("="*60)
    logging.info("QUY TRÌNH TẠO DATASET HỢP ĐỒNG LAO ĐỘNG")
    logging.info("="*60)
    
    # Bước 1: Tải từ nguồn đầu tiên
    if not run_script('download_hop_dong.py', 
                     'Tải mẫu từ thuvienphapluat.vn (nguồn 1)'):
        logging.warning("Bỏ qua lỗi và tiếp tục...")
    
    # Bước 2: Tải từ nhiều nguồn khác
    if not run_script('download_more_sources.py',
                     'Tải mẫu từ nhiều nguồn (amis, 1office, cogover...)'):
        logging.warning("Bỏ qua lỗi và tiếp tục...")
    
    # Bước 3: Tải văn bản pháp luật
    if not run_script('download_legal_docs.py',
                     'Tải văn bản pháp luật (Luật 91/2025, Nghị định 356, Bộ luật Lao động)'):
        logging.warning("Bỏ qua lỗi và tiếp tục...")
    
    # Bước 4: Tạo biến thể
    logging.info("\n" + "="*60)
    logging.info("BƯỚC 4: TẠO BIẾN THỂ")
    logging.info("="*60)
    logging.info("Tạo 300 biến thể từ các mẫu đã tải...")
    
    try:
        subprocess.run([
            sys.executable, 
            'generate_variants.py',
            '--source', 'hop_dong_mau_da_nguon',
            '--output', 'hop_dong_bien_the',
            '--variants', '15',
            '--max', '300'
        ])
    except Exception as e:
        logging.error(f"Lỗi khi tạo biến thể: {e}")
    
    # Tổng kết
    logging.info("\n" + "="*60)
    logging.info("HOÀN THÀNH QUY TRÌNH")
    logging.info("="*60)
    logging.info("Kiểm tra các thư mục:")
    logging.info("  - hop_dong_mau_thuvienphapluat/ (nguồn 1)")
    logging.info("  - hop_dong_mau_da_nguon/ (nhiều nguồn)")
    logging.info("  - luat_phap_ly_2026/ (văn bản pháp luật)")
    logging.info("  - hop_dong_bien_the/ (300 biến thể)")
    logging.info("="*60)

if __name__ == "__main__":
    main()
