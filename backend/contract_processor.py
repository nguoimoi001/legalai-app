"""
Contract Processing Service
Handles file upload, text extraction, and clause splitting
"""
import os
import re
from typing import List, Dict
from datetime import datetime
import hashlib

class ContractProcessor:
    def __init__(self, upload_dir: str = "uploads"):
        self.upload_dir = upload_dir
        os.makedirs(upload_dir, exist_ok=True)
    
    def save_file(self, file_content: bytes, filename: str) -> Dict:
        """Save uploaded file and return metadata"""
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_hash = hashlib.md5(file_content).hexdigest()[:8]
        safe_filename = re.sub(r'[^\w\s.-]', '', filename)
        unique_filename = f"{timestamp}_{file_hash}_{safe_filename}"
        
        file_path = os.path.join(self.upload_dir, unique_filename)
        
        with open(file_path, 'wb') as f:
            f.write(file_content)
        
        return {
            "file_path": file_path,
            "file_name": filename,
            "file_size": len(file_content),
            "file_hash": file_hash,
            "file_type": self._get_file_type(filename)
        }
    
    def _get_file_type(self, filename: str) -> str:
        """Get file extension"""
        return os.path.splitext(filename)[1].lower()
    
    def extract_text(self, file_path: str) -> str:
        """Extract text from file (supports .txt, .pdf, .docx)"""
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == '.txt':
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        
        elif file_ext == '.pdf':
            try:
                import PyPDF2
                with open(file_path, 'rb') as f:
                    reader = PyPDF2.PdfReader(f)
                    text = ""
                    for page in reader.pages:
                        text += page.extract_text()
                    return text
            except ImportError:
                return self._read_as_text(file_path)
        
        elif file_ext in ['.docx', '.doc']:
            try:
                import docx
                doc = docx.Document(file_path)
                return "\n".join([para.text for para in doc.paragraphs])
            except ImportError:
                return self._read_as_text(file_path)
        
        else:
            return self._read_as_text(file_path)
    
    def _read_as_text(self, file_path: str) -> str:
        """Fallback: read file as plain text"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except:
            with open(file_path, 'r', encoding='latin-1') as f:
                return f.read()
    
    def split_clauses(self, text: str) -> List[Dict]:
        """
        Split contract text into clauses
        Looks for patterns like "Điều 1:", "1.", "Article 1", etc.
        Returns full clause content, not just headers
        """
        clauses = []
        
        # Improved patterns to capture FULL clause content until next clause
        # Pattern for "Điều X:" format - Vietnamese contracts
        dieu_pattern = r'Điều\s+(\d+)[:\.]?\s*([^\n]*)\n?(.*?)(?=Điều\s+\d+[:\.]?|$)'
        
        matches = list(re.finditer(dieu_pattern, text, re.DOTALL | re.IGNORECASE))
        
        if matches:
            for match in matches:
                clause_num = match.group(1)
                clause_title = match.group(2).strip() if match.group(2) else ""
                clause_body = match.group(3).strip() if match.group(3) else ""
                
                # Combine title and body for full content
                full_content = clause_title
                if clause_body:
                    full_content = f"{clause_title}\n{clause_body}" if clause_title else clause_body
                
                if full_content and len(full_content) > 5:
                    clauses.append({
                        "number": int(clause_num),
                        "title": clause_title[:200] if clause_title else None,
                        "text": full_content[:5000]  # Allow longer content
                    })
            
            if clauses:
                return clauses
        
        # Try pattern for numbered items: "1.", "2.", etc.
        numbered_pattern = r'(?:^|\n)(\d+)\.\s*([^\n]+)\n?(.*?)(?=\n\d+\.\s|$)'
        matches = list(re.finditer(numbered_pattern, text, re.DOTALL))
        
        if matches:
            for match in matches:
                clause_num = match.group(1)
                clause_title = match.group(2).strip() if match.group(2) else ""
                clause_body = match.group(3).strip() if match.group(3) else ""
                
                full_content = clause_title
                if clause_body:
                    full_content = f"{clause_title}\n{clause_body}" if clause_title else clause_body
                
                if full_content and len(full_content) > 5:
                    clauses.append({
                        "number": int(clause_num),
                        "title": clause_title[:200] if clause_title else None,
                        "text": full_content[:5000]
                    })
            
            if clauses:
                return clauses
        
        # Try Article pattern for English contracts
        article_pattern = r'Article\s+(\d+)[:\.]?\s*([^\n]*)\n?(.*?)(?=Article\s+\d+[:\.]?|$)'
        matches = list(re.finditer(article_pattern, text, re.DOTALL | re.IGNORECASE))
        
        if matches:
            for match in matches:
                clause_num = match.group(1)
                clause_title = match.group(2).strip() if match.group(2) else ""
                clause_body = match.group(3).strip() if match.group(3) else ""
                
                full_content = clause_title
                if clause_body:
                    full_content = f"{clause_title}\n{clause_body}" if clause_title else clause_body
                
                if full_content and len(full_content) > 5:
                    clauses.append({
                        "number": int(clause_num),
                        "title": clause_title[:200] if clause_title else None,
                        "text": full_content[:5000]
                    })
            
            if clauses:
                return clauses
        
        # If no patterns found, split by double newlines (paragraphs)
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        clauses = [
            {
                "number": i+1, 
                "title": p[:100] if len(p) > 100 else p,
                "text": p[:5000]
            }
            for i, p in enumerate(paragraphs)
            if len(p) > 30
        ]
        
        return clauses

# Singleton instance
contract_processor = ContractProcessor()
