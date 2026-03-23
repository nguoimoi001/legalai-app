from sqlalchemy import Column, String, DateTime, Integer, Text, Enum, Float, Boolean, ForeignKey, ARRAY
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from database import Base
import uuid
from datetime import datetime
import enum

# Enums
class UserRole(str, enum.Enum):
    admin = "admin"
    legal_counsel = "legal_counsel"
    hr_manager = "hr_manager"
    viewer = "viewer"

class ContractStatus(str, enum.Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"
    cancelled = "cancelled"  # Thêm status mới cho jobs bị ngắt

class RiskLevel(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"

# Models
class User(Base):
    __tablename__ = "users"
    
    id = Column(String(50), primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.viewer)
    department = Column(String(100))
    phone = Column(String(20))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    
    # Relationships
    contracts = relationship("Contract", back_populates="user")

class Contract(Base):
    __tablename__ = "contracts"
    
    id = Column(String(50), primary_key=True)
    user_id = Column(String(50), ForeignKey("users.id"), nullable=False)
    file_name = Column(String(255), nullable=False)
    file_path = Column(Text, nullable=False)
    file_size = Column(Integer)
    file_type = Column(String(50))
    status = Column(Enum(ContractStatus), default=ContractStatus.pending)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    processing_started_at = Column(DateTime)
    processing_completed_at = Column(DateTime)
    error_message = Column(Text)
    
    # Progress tracking
    processing_progress = Column(Integer, default=0)  # 0-100%
    current_clause_index = Column(Integer, default=0)  # Current clause being processed
    processing_message = Column(String(255))  # Current step message
    
    # Analysis results
    total_clauses = Column(Integer, default=0)
    risk_high_count = Column(Integer, default=0)
    risk_medium_count = Column(Integer, default=0)
    risk_low_count = Column(Integer, default=0)
    overall_risk_score = Column(Float)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="contracts")
    clauses = relationship("Clause", back_populates="contract", cascade="all, delete-orphan")

class Clause(Base):
    __tablename__ = "clauses"
    
    id = Column(String(50), primary_key=True)
    contract_id = Column(String(50), ForeignKey("contracts.id"), nullable=False)
    clause_number = Column(String(50), nullable=False)  # Changed to String
    clause_title = Column(String(255))  # Added
    clause_content = Column(Text, nullable=False)  # Changed from content
    position_index = Column(Integer, nullable=False, default=0)  # Required field
    category = Column(String(100))
    category_confidence = Column(Float)  # Added
    risk_level = Column(Enum(RiskLevel), default=RiskLevel.low)
    risk_score = Column(Float)
    explanation = Column(Text)
    legal_references = Column(ARRAY(String))
    recommendations = Column(Text)
    clause_metadata = Column("metadata", JSONB)  # Use column name mapping
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    contract = relationship("Contract", back_populates="clauses")

class LegalRule(Base):
    __tablename__ = "legal_rules"
    
    id = Column(String(50), primary_key=True)
    rule_name = Column(String(255), nullable=False)
    rule_description = Column(Text)
    category = Column(String(100))
    risk_level = Column(Enum(RiskLevel), nullable=False)
    keywords = Column(ARRAY(String))
    legal_basis = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)

class LegalDocument(Base):
    __tablename__ = "legal_documents"
    
    id = Column(String(50), primary_key=True)
    doc_code = Column(String(100), unique=True, nullable=False, index=True)
    doc_name = Column(String(500), nullable=False)
    doc_type = Column(String(100))
    issued_date = Column(DateTime)
    effective_date = Column(DateTime, index=True)
    issuing_body = Column(String(255))
    summary = Column(Text)
    full_text = Column(Text)
    file_path = Column(Text)
    file_size = Column(Integer)
    text_length = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ReindexTask(Base):
    __tablename__ = "reindex_tasks"
    
    id = Column(String(50), primary_key=True)
    task_id = Column(String(100), unique=True, nullable=False, index=True)
    status = Column(String(20), nullable=False, index=True)
    progress = Column(Integer, default=0)
    total_documents = Column(Integer)
    processed_documents = Column(Integer, default=0)
    current_document = Column(String(500))
    total_chunks = Column(Integer)
    index_size_mb = Column(Float)
    error_message = Column(Text)
    started_at = Column(DateTime, index=True)
    completed_at = Column(DateTime)
    duration_seconds = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(String(50), primary_key=True)
    user_id = Column(String(50), nullable=False, index=True)
    user_email = Column(String(255), nullable=False)
    action = Column(String(100), nullable=False, index=True)
    resource_type = Column(String(50))
    resource_id = Column(String(100))
    details = Column(JSONB)
    ip_address = Column(String(45))
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
