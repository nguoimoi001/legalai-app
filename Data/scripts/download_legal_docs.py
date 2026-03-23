#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script tải văn bản pháp luật Việt Nam 2026
Tải Luật PDPD 91/2025, Nghị định 356, Bộ luật Lao động
"""

import os
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import logging
from pathlib import Path
from tqdm import tqdm

# Cấu hình logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('download_legal_log.txt', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class LegalDocDownloader:
    def __init__(self, output_folder='luat_phap_ly_2026'):
        self.output_folder = output_folder
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7'
        })
        self.downloaded_files = []
        self.failed_files = []
        
        # Tạo thư mục output
        Path(self.output_folder).mkdir(parents=True, exist_ok=True)
        
        # Danh sách nguồn
        self.sources = self.get_legal_sources()
    
    def get_legal_sources(self):
        """Danh sách các nguồn văn bản pháp luật"""
        return [
            # Luật Bảo vệ dữ liệu cá nhân 91/2025
            {
                'name': 'Luật PDPD 91/2025',
                'type': 'page',
                'url': 'https://thuvienphapluat.vn/van-ban/Bo-may-hanh-chinh/Luat-Bao-ve-du-lieu-ca-nhan-2025-so-91-2025-QH15-625628.aspx',
                'keywords': ['luat-91', 'pdpd', 'du-lieu-ca-nhan']
            },
            {
                'name': 'Luật 91/2025 PDF (luatvietnam.vn)',
                'type': 'direct',
                'url': 'https://static3.luatvietnam.vn/uploaded/others/2025/08/21/luat-91-2025-qh15_2108094941.pdf',
                'filename': 'Luat-91-2025-QH15-PDPD.pdf'
            },
            # Nghị định 356/2025
            {
                'name': 'Nghị định 356/2025',
                'type': 'page',
                'url': 'https://thuvienphapluat.vn/van-ban/Quyen-dan-su/Nghi-dinh-356-2025-ND-CP-huong-dan-Luat-Bao-ve-du-lieu-ca-nhan-687428.aspx',
                'keywords': ['nghi-dinh-356', '356-2025', 'nd-cp']
            },
            # Bộ luật Lao động 2019
            {
                'name': 'Bộ luật Lao động 2019',
                'type': 'page',
                'url': 'https://thuvienphapluat.vn/van-ban/Lao-dong-Tien-luong/Bo-Luat-lao-dong-2019-333670.aspx',
                'keywords': ['bo-luat-lao-dong', 'lao-dong-2019']
            },
            {
                'name': 'Bộ luật Lao động PDF (vbpl.vn)',
                'type': 'direct',
                'url': 'https://vbpl.vn/FileData/TW/Lists/vbpq/Attachments/139264/VanBanGoc_BO%20LUAT%2045%20QH14.pdf',
                'filename': 'Bo-Luat-Lao-Dong-2019.pdf'
            },
            # Mẫu hợp đồng bổ sung
            {
                'name': 'Mẫu HĐLĐ 2026',
                'type': 'page',
                'url': 'https://thuvienphapluat.vn/phap-luat-doanh-nghiep/bai-viet/file-word-mau-hop-dong-lao-dong-moi-nhat-2026-va-huong-dan-dien-17588.html',
                'keywords': ['hop-dong-lao-dong', 'mau-hdld']
            }
        ]
    
    def download_file(self, url, filename, show_progress=True):
        """Tải file từ URL với progress bar"""
        filepath = os.path.join(self.output_folder, filename)
        
        # Kiểm tra file đã tồn tại
        if os.path.exists(filepath):
            logging.info(f"File đã tồn tại: {filename}")
            return True
        
        try:
            logging.info(f"Đang tải: {filename}")
            logging.info(f"URL: {url}")
            
            response = self.session.get(url, timeout=60, stream=True)
            response.raise_for_status()
            
            # Lấy kích thước file
            total_size = int(response.headers.get('content-length', 0))
            
            # Tải file với progress bar
            with open(filepath, 'wb') as f:
                if show_progress and total_size > 0:
                    with tqdm(total=total_size, unit='B', unit_scale=True, desc=filename) as pbar:
                        for chunk in response.iter_content(chunk_size=8192):
                            if chunk:
                                f.write(chunk)
                                pbar.update(len(chunk))
                else:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
            
            file_size = os.path.getsize(filepath)
            logging.info(f"✓ Tải thành công: {filename} ({file_size:,} bytes)")
            return True
            
        except Exception as e:
            logging.error(f"✗ Lỗi khi tải {filename}: {e}")
            if os.path.exists(filepath):
                os.remove(filepath)
            return False

    def find_download_links_in_page(self, url, keywords):
        """Tìm link tải trong trang văn bản pháp luật"""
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
                
                # Kiểm tra điều kiện tải về
                is_download_text = any(kw in text for kw in [
                    'tải về', 'tải đầy đủ', 'download', 'tải', 
                    'toàn văn', 'file word', 'file pdf'
                ])
                
                # Kiểm tra extension
                is_doc_file = any(ext in href.lower() for ext in [
                    '.pdf', '.doc', '.docx', '.zip'
                ])
                
                # Kiểm tra keywords
                has_keyword = any(kw in href.lower() for kw in keywords)
                
                # Kiểm tra các class/id đặc biệt của thuvienphapluat.vn
                link_class = ' '.join(link.get('class', [])).lower()
                is_download_button = any(cls in link_class for cls in [
                    'download', 'btn-download', 'tai-ve'
                ])
                
                if is_download_text or is_doc_file or has_keyword or is_download_button:
                    absolute_url = urljoin(url, href)
                    
                    # Bỏ qua link javascript và anchor
                    if absolute_url.startswith(('http://', 'https://')):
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
            
            logging.info(f"Tìm thấy {len(unique_links)} link tiềm năng")
            return unique_links
            
        except Exception as e:
            logging.error(f"Lỗi khi phân tích trang {url}: {e}")
            return []
    
    def get_filename_from_url(self, url, prefix='document'):
        """Tạo tên file từ URL"""
        parsed = urlparse(url)
        filename = os.path.basename(parsed.path)
        
        # Nếu không có extension hợp lệ
        if not any(filename.lower().endswith(ext) for ext in ['.pdf', '.doc', '.docx', '.zip']):
            # Thử lấy từ query string
            if '.pdf' in url.lower():
                filename = f"{prefix}.pdf"
            elif '.doc' in url.lower():
                filename = f"{prefix}.doc"
            else:
                filename = f"{prefix}.pdf"
        
        # Làm sạch tên file
        filename = filename.replace('%20', '_').replace(' ', '_')
        
        # Decode URL encoding
        try:
            from urllib.parse import unquote
            filename = unquote(filename)
        except:
            pass
        
        return filename
    
    def process_direct_source(self, source):
        """Xử lý nguồn tải trực tiếp"""
        url = source['url']
        filename = source['filename']
        
        if self.download_file(url, filename):
            self.downloaded_files.append(filename)
        else:
            self.failed_files.append({'url': url, 'name': filename})
    
    def process_page_source(self, source):
        """Xử lý nguồn từ trang web"""
        url = source['url']
        keywords = source.get('keywords', [])
        
        # Tìm link trong trang
        links = self.find_download_links_in_page(url, keywords)
        
        if not links:
            logging.warning(f"Không tìm thấy link tải nào trong {source['name']}")
            return
        
        # Tải từng file
        for i, link_info in enumerate(links, 1):
            link_url = link_info['url']
            
            # Bỏ qua link không phải file
            if not any(ext in link_url.lower() for ext in ['.pdf', '.doc', '.docx', '.zip']):
                continue
            
            filename = self.get_filename_from_url(link_url, source['name'].replace(' ', '_'))
            
            if self.download_file(link_url, filename, show_progress=True):
                self.downloaded_files.append(filename)
            else:
                self.failed_files.append({'url': link_url, 'name': filename})
            
            # Delay giữa các file
            if i < len(links):
                time.sleep(2)
    
    def run(self):
        """Chạy tải tất cả văn bản pháp luật"""
        logging.info("="*60)
        logging.info("BẮT ĐẦU TẢI VĂN BẢN PHÁP LUẬT 2026")
        logging.info("="*60)
        
        for index, source in enumerate(self.sources, 1):
            logging.info(f"\n{'='*60}")
            logging.info(f"[{index}/{len(self.sources)}] {source['name']}")
            logging.info(f"{'='*60}")
            
            if source['type'] == 'direct':
                self.process_direct_source(source)
            elif source['type'] == 'page':
                self.process_page_source(source)
            
            # Delay giữa các nguồn
            if index < len(self.sources):
                logging.info(f"\nChờ 3 giây trước khi chuyển nguồn tiếp theo...")
                time.sleep(3)
        
        self.print_summary()
    
    def print_summary(self):
        """Tổng kết kết quả"""
        logging.info("\n" + "="*60)
        logging.info("TỔNG KẾT")
        logging.info("="*60)
        logging.info(f"Tổng số file tải thành công: {len(self.downloaded_files)}")
        logging.info(f"Tổng số file lỗi: {len(self.failed_files)}")
        
        if self.downloaded_files:
            logging.info("\n✓ Các file đã tải:")
            for filename in self.downloaded_files:
                filepath = os.path.join(self.output_folder, filename)
                if os.path.exists(filepath):
                    size = os.path.getsize(filepath)
                    logging.info(f"  - {filename} ({size:,} bytes)")
        
        if self.failed_files:
            logging.info("\n✗ Các file lỗi:")
            for item in self.failed_files:
                logging.info(f"  - {item['name']}: {item['url']}")
        
        logging.info(f"\nFile được lưu tại: {os.path.abspath(self.output_folder)}")
        logging.info("="*60)


def main():
    """Hàm main"""
    print("="*60)
    print("SCRIPT TẢI VĂN BẢN PHÁP LUẬT VIỆT NAM 2026")
    print("="*60)
    print("\nĐang tải:")
    print("  1. Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15")
    print("  2. Nghị định 356/2025/NĐ-CP")
    print("  3. Bộ luật Lao động 2019")
    print("  4. Mẫu hợp đồng lao động 2026")
    print("\n" + "="*60 + "\n")
    
    downloader = LegalDocDownloader()
    downloader.run()


if __name__ == "__main__":
    main()
