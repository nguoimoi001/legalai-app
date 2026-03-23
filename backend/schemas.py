from pydantic import BaseModel, EmailStr, UUID4
from datetime import datetime
from typing import Optional, List
from enum import Enum

# Enums
class UserRole(str, Enum):
    admin = "admin"
    legal_counsel = "legal_counsel"
    hr_manager = "hr_manager"
    viewer = "viewer"

class ContractStatus(str, Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"

class RiskLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"

# Auth Schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    role: UserRole
    department: Optional[str] = None
    phone: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: str  # Changed from UUID4 to str for custom ID format (U_001, U_002, etc.)
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Contract Schemas
class ContractBase(BaseModel):
    file_name: str
    file_type: Optional[str] = None

class ContractCreate(ContractBase):
    file_path: str
    file_size: Optional[int] = None

class ContractResponse(ContractBase):
    id: str  # Changed from UUID4 to str for custom ID format (C_001, C_002, etc.)
    user_id: str  # Changed from UUID4 to str
    status: ContractStatus
    uploaded_at: datetime
    processing_completed_at: Optional[datetime] = None
    total_clauses: int
    risk_high_count: int
    risk_medium_count: int
    risk_low_count: int  # Changed from risk_safe_count to match database
    overall_risk_score: Optional[float] = None
    
    # Progress tracking
    processing_progress: int = 0  # 0-100%
    current_clause_index: int = 0
    processing_message: Optional[str] = None
    
    class Config:
        from_attributes = True

# Clause Schemas
class ClauseResponse(BaseModel):
    id: str
    contract_id: str
    clause_number: str  # Changed to str to match model
    clause_title: Optional[str] = None
    clause_content: str  # Changed from clause_text to match model
    position_index: int
    category: Optional[str] = None
    risk_level: RiskLevel
    risk_score: Optional[float] = None
    explanation: Optional[str] = None
    legal_references: Optional[List[str]] = None
    recommendations: Optional[str] = None
    
    class Config:
        from_attributes = True

# Dashboard Stats
class DashboardStats(BaseModel):
    total_contracts: int
    risk_high: int
    risk_medium: int
    risk_safe: int  # This will map to risk_low_count in database
    risk_high_percent: float
    risk_medium_percent: float
    risk_safe_percent: float

class RecentContract(BaseModel):
    id: str  # Changed from UUID4 to str
    file_name: str
    uploaded_at: datetime
    status: ContractStatus
    risk_high_count: int
    risk_medium_count: int
    risk_low_count: int  # Changed from risk_safe_count to match database
    
    class Config:
        from_attributes = True

# Legal Rule Schemas
class LegalRuleResponse(BaseModel):
    id: str  # Changed from UUID4 to str
    rule_name: str
    rule_description: Optional[str] = None
    category: Optional[str] = None
    risk_level: RiskLevel
    keywords: Optional[List[str]] = None
    legal_basis: Optional[str] = None
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Legal Document Schemas
class LegalDocumentCreate(BaseModel):
    doc_code: str
    doc_name: str
    doc_type: Optional[str] = None
    issued_date: Optional[datetime] = None
    effective_date: Optional[datetime] = None
    issuing_body: Optional[str] = None
    summary: Optional[str] = None
    auto_reindex: bool = False

class LegalDocumentResponse(BaseModel):
    id: str
    doc_code: str
    doc_name: str
    doc_type: Optional[str] = None
    issued_date: Optional[datetime] = None
    effective_date: Optional[datetime] = None
    issuing_body: Optional[str] = None
    summary: Optional[str] = None
    file_path: Optional[str] = None
    file_size: Optional[int] = None
    text_length: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class LegalDocumentDetailResponse(LegalDocumentResponse):
    full_text: Optional[str] = None

# VectorStore Schemas
class SourceDocumentInfo(BaseModel):
    doc_code: str
    doc_name: str
    chunks: int

class VectorStoreStatusResponse(BaseModel):
    status: str  # healthy, warning, error
    total_chunks: int
    index_size_mb: float
    last_indexed: Optional[datetime] = None
    source_documents: List[SourceDocumentInfo]
    warnings: List[str]
    error: Optional[str] = None

# Reindex Schemas
class ReindexStartResponse(BaseModel):
    success: bool
    task_id: str
    message: str
    estimated_duration_minutes: Optional[int] = None

class ReindexProgressResponse(BaseModel):
    task_id: str
    status: str  # pending, in_progress, completed, failed
    progress: int  # 0-100
    current_document: Optional[str] = None
    total_documents: Optional[int] = None
    processed_documents: Optional[int] = None
    total_chunks: Optional[int] = None
    index_size_mb: Optional[float] = None
    message: Optional[str] = None
    error: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[int] = None

# Audit Log Schemas
class AuditLogResponse(BaseModel):
    id: str
    user_id: str
    user_email: str
    action: str
    resource_type: Optional[str] = None
    resource_id: Optional[str] = None
    details: Optional[dict] = None
    ip_address: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
