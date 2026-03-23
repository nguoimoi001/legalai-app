#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script tải mẫu hợp đồng lao động từ thuvienphapluat.vn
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
        logging.FileHandler('download_log.txt', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class HopDongDownloader:
    def __init__(self, url, output_folder='hop_dong_mau_thuvienphapluat'):
        self.url = url
        self.output_folder = output_folder
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.downloaded_files = []
        self.failed_files = []
        
        # Tạo thư mục output nếu chưa có
        Path(self.output_folder).mkdir(parents=True, exist_ok=True)
    
    def get_page_content(self):
        """Lấy nội dung trang web"""
        try:
            logging.info(f"Đang truy cập: {self.url}")
            response = self.session.get(self.url, timeout=30)
            response.raise_for_status()
            response.encoding = 'utf-8'
            return response.text
        except Exception as e:
            logging.error(f"Lỗi khi truy cập trang: {e}")
            return None
    
    def find_download_links(self, html_content):
        """Tìm tất cả link tải về"""
        soup = BeautifulSoup(html_content, 'html.parser')
        download_links = []
        
        # Tìm các link trong nội dung bài viết
        article_content = soup.find('div', class_='content') or soup.find('article') or soup
        
        # Tìm tất cả các thẻ <a>
        all_links = article_content.find_all('a', href=True)
        
        for link in all_links:
            href = link.get('href', '')
            text = link.get_text(strip=True).lower()
            
            # Kiểm tra điều kiện lọc
            is_download_text = any(keyword in text for keyword in ['tải về', 'tải đầy đủ', 'download', 'tải'])
            is_doc_link = any(ext in href.lower() for ext in ['.doc', '.docx', '.pdf'])
            is_contract_link = 'mau-hop-dong' in href.lower()
            
            if is_download_text or is_doc_link or is_contract_link:
                # Chuyển relative URL thành absolute URL
                absolute_url = urljoin(self.url, href)
                download_links.append({
                    'url': absolute_url,
                    'text': link.get_text(strip=True)
                })
        
        # Loại bỏ duplicate
        unique_links = []
        seen_urls = set()
        for link in download_links:
            if link['url'] not in seen_urls:
                seen_urls.add(link['url'])
                unique_links.append(link)
        
        logging.info(f"Tìm thấy {len(unique_links)} link tải về")
        return unique_links
    
    def get_filename_from_url(self, url, index):
        """Lấy tên file từ URL"""
        parsed = urlparse(url)
        filename = os.path.basename(parsed.path)
        
        # Nếu không có extension, thử lấy từ URL
        if not any(filename.lower().endswith(ext) for ext in ['.doc', '.docx', '.pdf']):
            # Tạo tên file mặc định
            if '.doc' in url.lower():
                filename = f"hop_dong_{index}.doc"
            elif '.pdf' in url.lower():
                filename = f"hop_dong_{index}.pdf"
            else:
                filename = f"hop_dong_{index}.doc"
        
        # Làm sạch tên file
        filename = filename.replace('%20', '_').replace(' ', '_')
        return filename

    def download_file(self, url, filename):
        """Tải file từ URL"""
        filepath = os.path.join(self.output_folder, filename)
        
        # Kiểm tra file đã tồn tại
        if os.path.exists(filepath):
            logging.info(f"File đã tồn tại: {filename}")
            return True
        
        try:
            logging.info(f"Đang tải: {filename}")
            response = self.session.get(url, timeout=60, stream=True)
            response.raise_for_status()
            
            # Lưu file
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            file_size = os.path.getsize(filepath)
            logging.info(f"✓ Tải thành công: {filename} ({file_size} bytes)")
            return True
            
        except Exception as e:
            logging.error(f"✗ Lỗi khi tải {filename}: {e}")
            # Xóa file lỗi nếu có
            if os.path.exists(filepath):
                os.remove(filepath)
            return False
    
    def run(self):
        """Chạy quá trình tải xuống"""
        logging.info("=" * 60)
        logging.info("BẮT ĐẦU TẢI MẪU HỢP ĐỒNG LAO ĐỘNG")
        logging.info("=" * 60)
        
        # Lấy nội dung trang
        html_content = self.get_page_content()
        if not html_content:
            logging.error("Không thể lấy nội dung trang web")
            return
        
        # Tìm link tải về
        download_links = self.find_download_links(html_content)
        
        if not download_links:
            logging.warning("Không tìm thấy link tải về nào")
            return
        
        # Tải từng file
        for index, link_info in enumerate(download_links, 1):
            url = link_info['url']
            text = link_info['text']
            
            logging.info(f"\n[{index}/{len(download_links)}] {text}")
            logging.info(f"URL: {url}")
            
            filename = self.get_filename_from_url(url, index)
            
            if self.download_file(url, filename):
                self.downloaded_files.append(filename)
            else:
                self.failed_files.append({'url': url, 'filename': filename})
            
            # Delay giữa các request (2-3 giây)
            if index < len(download_links):
                delay = 2.5
                logging.info(f"Chờ {delay} giây...")
                time.sleep(delay)
        
        # Tổng kết
        self.print_summary()
    
    def print_summary(self):
        """In tổng kết kết quả"""
        logging.info("\n" + "=" * 60)
        logging.info("TỔNG KẾT")
        logging.info("=" * 60)
        logging.info(f"Tổng số file tải thành công: {len(self.downloaded_files)}")
        logging.info(f"Tổng số file lỗi: {len(self.failed_files)}")
        
        if self.downloaded_files:
            logging.info("\n✓ Các file đã tải:")
            for filename in self.downloaded_files:
                logging.info(f"  - {filename}")
        
        if self.failed_files:
            logging.info("\n✗ Các file lỗi:")
            for item in self.failed_files:
                logging.info(f"  - {item['filename']}: {item['url']}")
        
        logging.info(f"\nFile được lưu tại: {os.path.abspath(self.output_folder)}")
        logging.info("=" * 60)


def main():
    url = "https://thuvienphapluat.vn/lao-dong-tien-luong/tong-hop-cac-mau-hop-dong-lao-dong-theo-bo-luat-lao-dong-moi-nhat-13145.html"
    
    downloader = HopDongDownloader(url)
    downloader.run()


if __name__ == "__main__":
    main()
