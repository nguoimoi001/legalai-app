#!/usr/bin/env python3
"""
Test Document Service functionality
"""

import os
from document_service import DocumentService, ValidationResult
from database import SessionLocal
from models import LegalDocument

def test_validation():
    """Test file validation"""
    print("\n" + "="*60)
    print("🧪 Testing File Validation")
    print("="*60)
    
    # Mock UploadFile class
    class MockFile:
        def __init__(self, filename, size=None):
            self.filename = filename
            self.size = size
    
    # Test valid PDF
    file = MockFile("test.pdf", size=10*1024*1024)
    result = DocumentService.validate_file(file)
    print(f"✅ Valid PDF: {result.valid}")
    
    # Test invalid extension
    file = MockFile("test.exe", size=10*1024*1024)
    result = DocumentService.validate_file(file)
    print(f"✅ Invalid extension rejected: {not result.valid}")
    print(f"   Error: {result.error}")
    
    # Test file too large
    file = MockFile("test.pdf", size=60*1024*1024)
    result = DocumentService.validate_file(file)
    print(f"✅ Large file rejected: {not result.valid}")
    print(f"   Error: {result.error}")
    
    # Test valid DOCX
    file = MockFile("test.docx", size=5*1024*1024)
    result = DocumentService.validate_file(file)
    print(f"✅ Valid DOCX: {result.valid}")
    
    # Test valid TXT
    file = MockFile("test.txt", size=1*1024*1024)
    result = DocumentService.validate_file(file)
    print(f"✅ Valid TXT: {result.valid}")

def test_text_extraction():
    """Test text extraction"""
    print("\n" + "="*60)
    print("🧪 Testing Text Extraction")
    print("="*60)
    
    # Create test TXT file
    test_file = "uploads/legal_docs/test_extraction.txt"
    os.makedirs("uploads/legal_docs", exist_ok=True)
    
    with open(test_file, "w", encoding="utf-8") as f:
        f.write("QUỐC HỘI\n" + "-"*50 + "\n\n")
        f.write("LUẬT THỬ NGHIỆM\n\n")
        f.write("Điều 1. Phạm vi điều chỉnh\n")
        f.write("Luật này quy định về...\n\n")
        f.write("Điều 2. Đối tượng áp dụng\n")
        f.write("Luật này áp dụng cho...\n")
    
    try:
        # Extract text
        text = DocumentService.extract_text(test_file, ".txt")
        print(f"✅ Text extracted: {len(text)} characters")
        print(f"   Preview: {text[:100]}...")
        
        # Validate text
        validation = DocumentService.validate_extracted_text(text)
        print(f"✅ Text validation: {validation.valid}")
        
    finally:
        # Cleanup
        if os.path.exists(test_file):
            os.remove(test_file)

def test_generate_id():
    """Test ID generation"""
    print("\n" + "="*60)
    print("🧪 Testing ID Generation")
    print("="*60)
    
    db = SessionLocal()
    try:
        doc_id = DocumentService.generate_document_id(db)
        print(f"✅ Generated ID: {doc_id}")
        print(f"   Format matches LD_XXX: {doc_id.startswith('LD_')}")
    finally:
        db.close()

def test_get_documents():
    """Test getting documents list"""
    print("\n" + "="*60)
    print("🧪 Testing Get Documents")
    print("="*60)
    
    db = SessionLocal()
    try:
        documents, total = DocumentService.get_documents(db, skip=0, limit=10)
        print(f"✅ Found {total} documents")
        
        if documents:
            print(f"   First document: {documents[0].doc_code} - {documents[0].doc_name}")
        else:
            print(f"   No documents in database yet")
    finally:
        db.close()

def main():
    print("\n" + "="*60)
    print("🧪 DOCUMENT SERVICE TESTS")
    print("="*60)
    
    test_validation()
    test_text_extraction()
    test_generate_id()
    test_get_documents()
    
    print("\n" + "="*60)
    print("✅ All tests completed!")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
