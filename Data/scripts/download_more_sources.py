#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script tải mẫu hợp đồng từ nhiều nguồn khác nhau
"""

import os
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import logging
from pathlib import Path

# Cấu hình logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('download_more_log.txt', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class MultiSourceDownloader:
    def __init__(self, output_folder='hop_dong_mau_da_nguon'):
        self.output_folder = output_folder
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.downloaded_files = []
        self.failed_files = []
        
        # Tạo thư mục output
        Path(self.output_folder).mkdir(parents=True, exist_ok=True)
        
        # Danh sách nguồn
        self.sources = self.get_all_sources()
    
    def get_all_sources(self):
        """Danh sách tất cả nguồn tải"""
        return [
            # Link trực tiếp từ thuvienphapluat.vn
            {
                'type': 'direct',
                'url': 'https://cdn.thuvienphapluat.vn/uploads/DanLuat-BanAn/2025/2/mau-hdxdth-so-1.doc',
                'name': 'mau-hdxdth-so-1.doc'
            },
            {
                'type': 'direct',
                'url': 'https://cdn.thuvienphapluat.vn/uploads/DanLuat-BanAn/2025/2/mau-hdxdth-so-2.doc',
                'name': 'mau-hdxdth-so-2.doc'
            },
            {
                'type': 'direct',
                'url': 'https://cdn.thuvienphapluat.vn/uploads/DanLuat-BanAn/2025/2/mau-hdxdth-so-3.doc',
                'name': 'mau-hdxdth-so-3.doc'
            },
            # Trang tổng hợp
            {
                'type': 'page',
                'url': 'https://thuvienphapluat.vn/banan/tin-tuc/tong-hop-mau-hop-dong-lao-dong-xac-dinh-thoi-han-moi-nhat-2025-file-word-theo-bo-luat-lao-dong-13414',
                'name': 'thuvienphapluat_tonghop_2025'
            },
            {
                'type': 'page',
                'url': 'https://thuvienphapluat.vn/phap-luat-doanh-nghiep/bai-viet/file-word-mau-hop-dong-lao-dong-moi-nhat-2026-va-huong-dan-dien-17588.html',
                'name': 'thuvienphapluat_2026'
            },
            {
                'type': 'page',
                'url': 'https://amis.misa.vn/35431/mau-hop-dong-lao-dong',
                'name': 'amis_misa'
            },
            {
                'type': 'page',
                'url': 'https://1office.vn/hop-dong-lao-dong',
                'name': '1office'
            },
            {
                'type': 'page',
                'url': 'https://cogover.com/vi/blog/mau-hop-dong-lao-dong',
                'name': 'cogover'
            }
        ]
    
    def download_direct_file(self, url, filename):
        """Tải file trực tiếp"""
        filepath = os.path.join(self.output_folder, filename)
        
        if os.path.exists(filepath):
            logging.info(f"File đã tồn tại: {filename}")
            return True
        
        try:
            logging.info(f"Đang tải: {filename}")
            response = self.session.get(url, timeout=60, stream=True)
            response.raise_for_status()
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            file_size = os.path.getsize(filepath)
            logging.info(f"✓ Tải thành công: {filename} ({file_size} bytes)")
            return True
            
        except Exception as e:
            logging.error(f"✗ Lỗi khi tải {filename}: {e}")
            if os.path.exists(filepath):
                os.remove(filepath)
            return False

    def find_download_links_in_page(self, url):
        """Tìm link tải trong trang"""
        try:
            logging.info(f"Đang phân tích trang: {url}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            soup = BeautifulSoup(response.text, 'html.parser')
            links = []
            
            # Tìm tất cả link
            for link in soup.find_all('a', href=True):
                href = link.get('href', '')
                text = link.get_text(strip=True).lower()
                
                # Kiểm tra điều kiện
                is_download = any(kw in text for kw in ['tải về', 'tải đầy đủ', 'download', 'tải'])
                is_doc = any(ext in href.lower() for ext in ['.doc', '.docx', '.pdf'])
                is_contract = 'hop-dong' in href.lower() or 'mau' in href.lower()
                
                if is_download or is_doc or is_contract:
                    absolute_url = urljoin(url, href)
                    links.append({
                        'url': absolute_url,
                        'text': link.get_text(strip=True)
                    })
            
            # Loại bỏ duplicate
            unique_links = []
            seen = set()
            for link in links:
                if link['url'] not in seen:
                    seen.add(link['url'])
                    unique_links.append(link)
            
            logging.info(f"Tìm thấy {len(unique_links)} link")
            return unique_links
            
        except Exception as e:
            logging.error(f"Lỗi khi phân tích trang {url}: {e}")
            return []
    
    def get_filename_from_url(self, url, prefix, index):
        """Tạo tên file từ URL"""
        parsed = urlparse(url)
        filename = os.path.basename(parsed.path)
        
        if not any(filename.lower().endswith(ext) for ext in ['.doc', '.docx', '.pdf']):
            filename = f"{prefix}_{index}.doc"
        
        filename = filename.replace('%20', '_').replace(' ', '_')
        return filename
    
    def process_source(self, source, index):
        """Xử lý một nguồn"""
        logging.info(f"\n{'='*60}")
        logging.info(f"[{index}] Nguồn: {source['name']}")
        logging.info(f"{'='*60}")
        
        if source['type'] == 'direct':
            # Tải trực tiếp
            if self.download_direct_file(source['url'], source['name']):
                self.downloaded_files.append(source['name'])
            else:
                self.failed_files.append({'url': source['url'], 'name': source['name']})
        
        elif source['type'] == 'page':
            # Tìm và tải từ trang
            links = self.find_download_links_in_page(source['url'])
            
            for i, link_info in enumerate(links, 1):
                url = link_info['url']
                
                # Bỏ qua link không phải file
                if not any(ext in url.lower() for ext in ['.doc', '.docx', '.pdf']):
                    continue
                
                filename = self.get_filename_from_url(url, source['name'], i)
                
                if self.download_direct_file(url, filename):
                    self.downloaded_files.append(filename)
                else:
                    self.failed_files.append({'url': url, 'name': filename})
                
                # Delay
                time.sleep(2)
    
    def run(self):
        """Chạy tải từ tất cả nguồn"""
        logging.info("="*60)
        logging.info("BẮT ĐẦU TẢI TỪ NHIỀU NGUỒN")
        logging.info("="*60)
        
        for index, source in enumerate(self.sources, 1):
            self.process_source(source, index)
            
            # Delay giữa các nguồn
            if index < len(self.sources):
                logging.info(f"\nChờ 3 giây trước khi chuyển nguồn tiếp theo...")
                time.sleep(3)
        
        self.print_summary()
    
    def print_summary(self):
        """Tổng kết"""
        logging.info("\n" + "="*60)
        logging.info("TỔNG KẾT")
        logging.info("="*60)
        logging.info(f"Tổng số file tải thành công: {len(self.downloaded_files)}")
        logging.info(f"Tổng số file lỗi: {len(self.failed_files)}")
        
        if self.downloaded_files:
            logging.info("\n✓ Các file đã tải:")
            for filename in self.downloaded_files:
                logging.info(f"  - {filename}")
        
        if self.failed_files:
            logging.info("\n✗ Các file lỗi:")
            for item in self.failed_files:
                logging.info(f"  - {item['name']}: {item['url']}")
        
        logging.info(f"\nFile được lưu tại: {os.path.abspath(self.output_folder)}")
        logging.info("="*60)


def main():
    downloader = MultiSourceDownloader()
    downloader.run()


if __name__ == "__main__":
    main()
