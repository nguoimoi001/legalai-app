"""
Document Service: Handle legal document operations
- File validation
- Text extraction from PDF, DOCX, TXT
- Document saving and deletion
- Usage checking
"""

import os
import shutil
from typing import Optional, Tuple, List
from datetime import datetime
from fastapi import UploadFile
from sqlalchemy.orm import Session
from PyPDF2 import PdfReader
from docx import Document as DocxDocument
import logging

from models import LegalDocument, Contract
from database import SessionLocal

logger = logging.getLogger(__name__)

# Constants
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE_MB = 50
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
MIN_TEXT_LENGTH = 100
UPLOAD_DIR = "uploads/legal_docs"

# Ensure upload directory exists
os.makedirs(UPLOAD_DIR, exist_ok=True)


class ValidationResult:
    """Result of file validation"""
    def __init__(self, valid: bool, error: Optional[str] = None):
        self.valid = valid
        self.error = error


class DocumentService:
    """Service for managing legal documents"""
    
    @staticmethod
    def validate_file(file: UploadFile) -> ValidationResult:
        """
        Validate uploaded file
        
        Args:
            file: Uploaded file object
            
        Returns:
            ValidationResult with valid flag and error message
        """
        # Check file extension
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in ALLOWED_EXTENSIONS:
            return ValidationResult(
                valid=False,
                error=f"Invalid file format. Only PDF, DOCX, and TXT files are supported."
            )
        
        # Check file size (if available)
        if hasattr(file, 'size') and file.size:
            if file.size > MAX_FILE_SIZE_BYTES:
                return ValidationResult(
                    valid=False,
                    error=f"File size exceeds {MAX_FILE_SIZE_MB}MB limit."
                )
        
        return ValidationResult(valid=True)
    
    @staticmethod
    def extract_text(file_path: str, file_type: str) -> str:
        """
        Extract text from document file
        
        Args:
            file_path: Path to the file
            file_type: File extension (.pdf, .docx, .txt)
            
        Returns:
            Extracted text content
            
        Raises:
            Exception: If extraction fails
        """
        try:
            if file_type == ".pdf":
                return DocumentService._extract_from_pdf(file_path)
            elif file_type == ".docx":
                return DocumentService._extract_from_docx(file_path)
            elif file_type == ".txt":
                return DocumentService._extract_from_txt(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_type}")
        except Exception as e:
            logger.error(f"Text extraction failed for {file_path}: {str(e)}")
            raise
    
    @staticmethod
    def _extract_from_pdf(file_path: str) -> str:
        """Extract text from PDF file"""
        reader = PdfReader(file_path)
        text_parts = []
        
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
        
        return "\n\n".join(text_parts)
    
    @staticmethod
    def _extract_from_docx(file_path: str) -> str:
        """Extract text from DOCX file"""
        doc = DocxDocument(file_path)
        text_parts = []
        
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)
        
        return "\n\n".join(text_parts)
    
    @staticmethod
    def _extract_from_txt(file_path: str) -> str:
        """Extract text from TXT file"""
        encodings = ['utf-8', 'utf-16', 'latin-1', 'cp1252']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
        
        # If all encodings fail, try with errors='ignore'
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    
    @staticmethod
    def validate_extracted_text(text: str) -> ValidationResult:
        """
        Validate extracted text content
        
        Args:
            text: Extracted text
            
        Returns:
            ValidationResult
        """
        if not text or len(text.strip()) < MIN_TEXT_LENGTH:
            return ValidationResult(
                valid=False,
                error=f"Extracted text is too short (minimum {MIN_TEXT_LENGTH} characters)."
            )
        
        return ValidationResult(valid=True)
    
    @staticmethod
    def generate_document_id(db: Session) -> str:
        """
        Generate unique document ID in format LD_001, LD_002, etc.
        
        Args:
            db: Database session
            
        Returns:
            Unique document ID
        """
        # Get the highest ID number
        result = db.query(LegalDocument).order_by(LegalDocument.id.desc()).first()
        
        if result:
            # Extract number from ID (e.g., "LD_001" -> 1)
            try:
                last_num = int(result.id.split('_')[1])
                new_num = last_num + 1
            except (IndexError, ValueError):
                new_num = 1
        else:
            new_num = 1
        
        return f"LD_{new_num:03d}"
    
    @staticmethod
    def save_document(
        db: Session,
        file: UploadFile,
        doc_code: str,
        doc_name: str,
        doc_type: Optional[str] = None,
        issued_date: Optional[datetime] = None,
        effective_date: Optional[datetime] = None,
        issuing_body: Optional[str] = None,
        summary: Optional[str] = None
    ) -> Tuple[LegalDocument, str]:
        """
        Save document to file system and database
        
        Args:
            db: Database session
            file: Uploaded file
            doc_code: Document code
            doc_name: Document name
            doc_type: Document type
            issued_date: Issued date
            effective_date: Effective date
            issuing_body: Issuing body
            summary: Summary
            
        Returns:
            Tuple of (LegalDocument, temp_file_path)
            
        Raises:
            Exception: If save fails
        """
        temp_file_path = None
        
        try:
            # Generate unique ID
            doc_id = DocumentService.generate_document_id(db)
            
            # Get file extension
            file_ext = os.path.splitext(file.filename)[1].lower()
            
            # Create safe filename
            safe_doc_code = doc_code.replace("/", "-").replace("\\", "-")
            filename = f"{doc_id}_{safe_doc_code}{file_ext}"
            file_path = os.path.join(UPLOAD_DIR, filename)
            
            # Save file to disk
            temp_file_path = file_path + ".tmp"
            with open(temp_file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            # Get file size
            file_size = os.path.getsize(temp_file_path)
            
            # Extract text
            extracted_text = DocumentService.extract_text(temp_file_path, file_ext)
            
            # Validate extracted text
            validation = DocumentService.validate_extracted_text(extracted_text)
            if not validation.valid:
                raise ValueError(validation.error)
            
            # Move from temp to permanent location
            shutil.move(temp_file_path, file_path)
            temp_file_path = None
            
            # Create database record
            legal_doc = LegalDocument(
                id=doc_id,
                doc_code=doc_code,
                doc_name=doc_name,
                doc_type=doc_type,
                issued_date=issued_date,
                effective_date=effective_date,
                issuing_body=issuing_body,
                summary=summary,
                full_text=extracted_text,
                file_path=file_path,
                file_size=file_size,
                text_length=len(extracted_text),
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            
            db.add(legal_doc)
            db.commit()
            db.refresh(legal_doc)
            
            logger.info(f"Document saved: {doc_id} - {doc_name}")
            
            return legal_doc, file_path
            
        except Exception as e:
            # Cleanup on failure
            if temp_file_path and os.path.exists(temp_file_path):
                os.remove(temp_file_path)
            
            db.rollback()
            logger.error(f"Failed to save document: {str(e)}")
            raise
    
    @staticmethod
    def delete_document(db: Session, doc_id: str) -> bool:
        """
        Delete document from database and file system
        
        Args:
            db: Database session
            doc_id: Document ID
            
        Returns:
            True if deleted successfully
            
        Raises:
            ValueError: If document not found
            Exception: If deletion fails
        """
        # Get document
        doc = db.query(LegalDocument).filter(LegalDocument.id == doc_id).first()
        if not doc:
            raise ValueError("Document not found")
        
        file_path = doc.file_path
        
        try:
            # Delete from database first
            db.delete(doc)
            db.commit()
            
            # Delete file from file system
            if file_path and os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"File deleted: {file_path}")
            
            logger.info(f"Document deleted: {doc_id}")
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to delete document {doc_id}: {str(e)}")
            raise
    
    @staticmethod
    def check_document_in_use(db: Session, doc_id: str) -> bool:
        """
        Check if document is currently being used in active analysis
        
        Args:
            db: Database session
            doc_id: Document ID
            
        Returns:
            True if document is in use
        """
        # Check if any contracts are currently processing
        # (In future, we might track which legal docs are used per contract)
        active_contracts = db.query(Contract).filter(
            Contract.status == "processing"
        ).count()
        
        # For now, if any contract is processing, consider all docs in use
        # In future enhancement, track specific doc usage per contract
        return active_contracts > 0
    
    @staticmethod
    def get_document(db: Session, doc_id: str) -> Optional[LegalDocument]:
        """Get document by ID"""
        return db.query(LegalDocument).filter(LegalDocument.id == doc_id).first()
    
    @staticmethod
    def get_documents(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None
    ) -> Tuple[List[LegalDocument], int]:
        """
        Get list of documents with pagination
        
        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
            search: Search term for doc_name
            
        Returns:
            Tuple of (documents list, total count)
        """
        query = db.query(LegalDocument)
        
        # Apply search filter
        if search:
            query = query.filter(LegalDocument.doc_name.ilike(f"%{search}%"))
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        documents = query.order_by(LegalDocument.created_at.desc()).offset(skip).limit(limit).all()
        
        return documents, total
    
    @staticmethod
    def check_duplicate_code(db: Session, doc_code: str, exclude_id: Optional[str] = None) -> bool:
        """
        Check if document code already exists
        
        Args:
            db: Database session
            doc_code: Document code to check
            exclude_id: Document ID to exclude from check (for updates)
            
        Returns:
            True if duplicate exists
        """
        query = db.query(LegalDocument).filter(LegalDocument.doc_code == doc_code)
        
        if exclude_id:
            query = query.filter(LegalDocument.id != exclude_id)
        
        return query.first() is not None


# Convenience function to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
