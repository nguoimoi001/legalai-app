from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, BackgroundTasks, Form
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from typing import List
import io

from database import get_db, engine
from models import Base, User, Contract, Clause, LegalRule, ContractStatus, RiskLevel, UserRole
from schemas import (
    LoginRequest, Token, UserResponse, ContractResponse, 
    ClauseResponse, DashboardStats, RecentContract, LegalRuleResponse
)
from auth import (
    verify_password, create_access_token, get_current_active_user,
    get_password_hash
)
from permissions import (
    require_admin, require_legal_or_admin, can_view_contract,
    can_edit_contract, can_delete_contract, get_role_display_name,
    get_role_permissions
)
from contract_processor import contract_processor

# Import Admin Routes
from admin_routes import router as admin_router

# Import Rule Management Routes (Dynamic Rules)
from rule_management_routes import router as rule_management_router

# Import AI Service - v2 with 8-Stage RAG Pipeline + Parallel Processing
# Import AI Service - v3 with Rule Engine + Risk Scoring (NEW)
import os

# Feature flag for v3 (Rule Engine + Risk Scoring)
USE_AI_V3 = os.getenv("USE_AI_V3", "false").lower() == "true"

if USE_AI_V3:
    # Use v3: Hybrid (Rule Engine + RAG + Risk Scoring)
    from ai_service_v3 import LegalAIServiceV3
    ai_service = LegalAIServiceV3()
    print("✅ Loaded AI Service v3 (Hybrid: Rule Engine + 8-Stage RAG + Risk Scoring)")
else:
    # Use v2: RAG only (with optional parallel processing)
    from ai_service_v2 import get_ai_service, LegalAIService
    from ai_service_parallel import get_parallel_service
    
    # Helper function to get workers from mode
    def get_workers_from_mode(mode: str = None) -> int:
        """Convert parallel mode to worker count"""
        if mode is None:
            mode = os.getenv("PARALLEL_MODE", "standard")
        
        mode_map = {
            'sequential': 1,
            'standard': 2,
            'fast': 4
        }
        return mode_map.get(mode.lower(), 2)  # Default to standard (2 workers)

    # Check if parallel processing is enabled
    ENABLE_PARALLEL = os.getenv("ENABLE_PARALLEL_PROCESSING", "true").lower() == "true"
    PARALLEL_MODE = os.getenv("PARALLEL_MODE", "standard")
    PARALLEL_WORKERS = get_workers_from_mode(PARALLEL_MODE)

    if ENABLE_PARALLEL and PARALLEL_WORKERS > 1:
        ai_service = get_parallel_service(max_workers=PARALLEL_WORKERS)
        print(f"✅ Loaded AI Service v2 (8-Stage RAG + Parallel: {PARALLEL_WORKERS} workers, mode: {PARALLEL_MODE})")
    else:
        ai_service = get_ai_service()
        print("✅ Loaded AI Service v2 (8-Stage RAG - Sequential)")

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="LegalAI Contract Analyzer API",
    description="Backend API for LegalAI Contract Analysis System",
    version="1.0.0"
)

# Base CORS middleware (robust for Flutter Web random localhost ports)
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Include Admin Routes
app.include_router(admin_router)

# Include Rule Management Routes
app.include_router(rule_management_router)

# Custom CORS middleware to handle dynamic localhost ports
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
import re

class DynamicCORSMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        origin = request.headers.get("origin", "")
        
        # Check if origin is localhost or 127.0.0.1 with any port
        is_allowed = bool(re.match(r'^https?://(localhost|127\.0\.0\.1)(:\d+)?$', origin))
        
        # Handle preflight OPTIONS request
        if request.method == "OPTIONS" and is_allowed:
            response = Response(status_code=200)
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS, PATCH"
            response.headers["Access-Control-Allow-Headers"] = "*"
            response.headers["Access-Control-Allow-Credentials"] = "true"
            response.headers["Access-Control-Max-Age"] = "600"
            return response
        
        response = await call_next(request)
        
        if is_allowed:
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers["Access-Control-Allow-Credentials"] = "true"
            response.headers["Access-Control-Expose-Headers"] = "*"
        
        return response

app.add_middleware(DynamicCORSMiddleware)

# ==================== AUTH ENDPOINTS ====================

@app.post("/api/auth/login", response_model=Token)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """Login endpoint"""
    user = db.query(User).filter(User.email == login_data.email).first()
    
    if not user or not verify_password(login_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email hoặc mật khẩu không đúng",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Update last login
    user.last_login = datetime.now(timezone.utc).replace(tzinfo=None)
    db.commit()
    
    # Create access token
    access_token = create_access_token(data={"sub": user.email})
    
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/api/auth/register", response_model=Token)
def register(
    email: str = Form(...),
    password: str = Form(...),
    full_name: str = Form(...),
    phone: str = Form(default=None),
    db: Session = Depends(get_db)
):
    """Register new user"""
    import uuid
    
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email đã được sử dụng"
        )
    
    # Create new user
    user_id = f"U_{uuid.uuid4().hex[:8]}"
    new_user = User(
        id=user_id,
        email=email,
        password_hash=get_password_hash(password),
        full_name=full_name,
        phone=phone,
        role=UserRole.viewer,  # Default role
        is_active=True,
        created_at=datetime.now(timezone.utc).replace(tzinfo=None)
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Create access token
    access_token = create_access_token(data={"sub": new_user.email})
    
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/api/auth/me")
def get_current_user_info(current_user: User = Depends(get_current_active_user)):
    """Get current user info with role and permissions"""
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role,
        "role_display": get_role_display_name(current_user.role),
        "department": current_user.department,
        "phone": current_user.phone,
        "is_active": current_user.is_active,
        "created_at": current_user.created_at.isoformat() if current_user.created_at else None,
        "last_login": current_user.last_login.isoformat() if current_user.last_login else None,
        "permissions": get_role_permissions(current_user.role)
    }


@app.delete("/api/auth/delete-account")
def delete_own_account(
    password: str = Form(...),
    delete_contracts: bool = Form(default=False),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    User self-delete account (PDPD compliance - Quyền xóa dữ liệu cá nhân)
    Yêu cầu xác nhận mật khẩu để đảm bảo an toàn
    """
    from auth import verify_password
    
    # Verify password
    if not verify_password(password, current_user.password_hash):
        raise HTTPException(status_code=401, detail="Mật khẩu không đúng")
    
    # Get user's contracts
    contracts = db.query(Contract).filter(Contract.uploaded_by == current_user.id).all()
    
    if delete_contracts:
        # Delete all contracts and related data
        for contract in contracts:
            # Delete clauses
            db.query(Clause).filter(Clause.contract_id == contract.id).delete()
            # Delete file
            if contract.file_path and os.path.exists(contract.file_path):
                os.remove(contract.file_path)
            db.delete(contract)
    else:
        # Anonymize contracts (keep data but remove user link)
        for contract in contracts:
            contract.uploaded_by = None
    
    # Log deletion for compliance
    from audit_service import AuditService
    AuditService.log_action(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="delete_own_account",
        resource_type="user",
        resource_id=current_user.id,
        details={
            "contracts_count": len(contracts),
            "contracts_deleted": delete_contracts,
            "reason": "user_request"
        }
    )
    
    # Delete user
    user_email = current_user.email
    db.delete(current_user)
    db.commit()
    
    return {
        "success": True,
        "message": f"Đã xóa tài khoản {user_email}",
        "contracts_affected": len(contracts),
        "contracts_deleted": delete_contracts,
        "note": "Dữ liệu đã được xóa theo yêu cầu của bạn (PDPD compliance)"
    }


# ==================== USER ENDPOINTS ====================

@app.get("/api/users", response_model=List[UserResponse])
def get_users(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Get all users (Admin only)"""
    users = db.query(User).offset(skip).limit(limit).all()
    return users

# ==================== CONTRACT ENDPOINTS ====================

@app.get("/api/contracts", response_model=List[ContractResponse])
def get_contracts(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get contracts (filtered by user role)"""
    query = db.query(Contract)
    
    # Admin and Legal Counsel can view all contracts
    if current_user.role not in ["admin", "legal_counsel"]:
        query = query.filter(Contract.user_id == current_user.id)
    
    total = query.count()
    contracts = query.order_by(Contract.uploaded_at.desc()).offset(skip).limit(limit).all()
    return contracts

@app.get("/api/contracts/processing")
def get_processing_contracts(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all contracts currently being processed by current user"""
    # Auto-expire stale processing jobs to avoid resurrecting very old tasks on login.
    max_processing_minutes = 120
    stale_before = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(minutes=max_processing_minutes)

    stale_contracts = db.query(Contract).filter(
        Contract.user_id == current_user.id,
        Contract.status == ContractStatus.processing,
        Contract.processing_started_at.isnot(None),
        Contract.processing_started_at < stale_before,
    ).all()

    if stale_contracts:
        for c in stale_contracts:
            c.status = ContractStatus.failed
            if not c.error_message:
                c.error_message = (
                    f"Tác vụ xử lý đã hết hạn sau {max_processing_minutes} phút. "
                    "Vui lòng phân tích lại nếu cần."
                )
        db.commit()

    contracts = db.query(Contract).filter(
        Contract.user_id == current_user.id,
        Contract.status == ContractStatus.processing
    ).order_by(Contract.processing_started_at.desc()).all()
    
    return {
        "processing_contracts": [
            {
                "contract_id": c.id,
                "file_name": c.file_name,
                "status": c.status.value,
                "started_at": c.processing_started_at.isoformat() if c.processing_started_at else None
            }
            for c in contracts
        ]
    }

@app.delete("/api/contracts/{contract_id}")
def delete_contract(
    contract_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete contract and its clauses (owner or admin)"""
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    
    if not contract:
        raise HTTPException(status_code=404, detail="Không tìm thấy hợp đồng")
    
    # Owner or admin can delete
    if contract.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Bạn không có quyền xóa hợp đồng này")
    
    # Delete clauses first
    db.query(Clause).filter(Clause.contract_id == contract_id).delete()
    
    # Delete file
    import os
    if contract.file_path and os.path.exists(contract.file_path):
        try:
            os.remove(contract.file_path)
        except:
            pass
    
    # Delete contract
    db.delete(contract)
    db.commit()
    
    return {"message": "Đã xóa hợp đồng thành công", "contract_id": contract_id}

@app.get("/api/contracts/{contract_id}", response_model=ContractResponse)
def get_contract(
    contract_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get contract by ID"""
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    
    if not contract:
        raise HTTPException(status_code=404, detail="Không tìm thấy hợp đồng")
    
    # Check permission using helper function
    if not can_view_contract(contract, current_user):
        raise HTTPException(status_code=403, detail="Bạn không có quyền xem hợp đồng này")
    
    return contract

@app.get("/api/contracts/{contract_id}/clauses", response_model=List[ClauseResponse])
def get_contract_clauses(
    contract_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get clauses for a contract"""
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    
    if not contract:
        raise HTTPException(status_code=404, detail="Không tìm thấy hợp đồng")
    
    # Check permission
    if not can_view_contract(contract, current_user):
        raise HTTPException(status_code=403, detail="Bạn không có quyền xem hợp đồng này")
    
    clauses = db.query(Clause).filter(Clause.contract_id == contract_id).order_by(Clause.clause_number).all()
    return clauses

# ==================== DASHBOARD ENDPOINTS ====================

@app.get("/api/dashboard/stats", response_model=DashboardStats)
def get_dashboard_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get dashboard statistics"""
    query = db.query(Contract)
    
    # Admin and Legal Counsel see all, others see only their own
    if current_user.role not in ["admin", "legal_counsel"]:
        query = query.filter(Contract.user_id == current_user.id)
    
    contracts = query.all()
    
    total_contracts = len(contracts)
    risk_high = sum(c.risk_high_count or 0 for c in contracts)
    risk_medium = sum(c.risk_medium_count or 0 for c in contracts)
    risk_safe = sum(c.risk_low_count or 0 for c in contracts)
    
    total_clauses = risk_high + risk_medium + risk_safe
    
    return {
        "total_contracts": total_contracts,
        "risk_high": risk_high,
        "risk_medium": risk_medium,
        "risk_safe": risk_safe,
        "risk_high_percent": (risk_high / total_clauses * 100) if total_clauses > 0 else 0,
        "risk_medium_percent": (risk_medium / total_clauses * 100) if total_clauses > 0 else 0,
        "risk_safe_percent": (risk_safe / total_clauses * 100) if total_clauses > 0 else 0,
    }

@app.get("/api/dashboard/recent-contracts", response_model=List[RecentContract])
def get_recent_contracts(
    limit: int = 5,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get recent contracts"""
    query = db.query(Contract)
    
    # Admin and Legal Counsel see all, others see only their own
    if current_user.role not in ["admin", "legal_counsel"]:
        query = query.filter(Contract.user_id == current_user.id)
    
    contracts = query.order_by(Contract.uploaded_at.desc()).limit(limit).all()
    return contracts

# ==================== LEGAL RULES ENDPOINTS ====================

@app.get("/api/legal-rules", response_model=List[LegalRuleResponse])
def get_legal_rules(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get legal rules (all authenticated users can view)"""
    rules = db.query(LegalRule).filter(LegalRule.is_active == True).offset(skip).limit(limit).all()
    return rules

@app.post("/api/legal-rules", response_model=LegalRuleResponse)
def create_legal_rule(
    rule_data: dict,
    current_user: User = Depends(require_legal_or_admin),
    db: Session = Depends(get_db)
):
    """Create legal rule (Admin or Legal Counsel only)"""
    # Implementation here
    raise HTTPException(status_code=501, detail="Not implemented yet")

@app.put("/api/legal-rules/{rule_id}", response_model=LegalRuleResponse)
def update_legal_rule(
    rule_id: str,
    rule_data: dict,
    current_user: User = Depends(require_legal_or_admin),
    db: Session = Depends(get_db)
):
    """Update legal rule (Admin or Legal Counsel only)"""
    # Implementation here
    raise HTTPException(status_code=501, detail="Not implemented yet")

@app.delete("/api/legal-rules/{rule_id}")
def delete_legal_rule(
    rule_id: str,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Delete legal rule (Admin only)"""
    # Implementation here
    raise HTTPException(status_code=501, detail="Not implemented yet")

# ==================== CONTRACT UPLOAD & ANALYSIS ====================

def process_contract_analysis(contract_id: str, file_path: str, db: Session):
    """Background task để phân tích hợp đồng"""
    import time
    start_time = time.time()
    
    try:
        print(f"[DEBUG] Starting to process contract {contract_id}")
        
        # Get contract
        contract = db.query(Contract).filter(Contract.id == contract_id).first()
        if not contract:
            print(f"[ERROR] Contract {contract_id} not found")
            return
        
        # Extract text
        print(f"[DEBUG] Extracting text from {file_path}")
        text = contract_processor.extract_text(file_path)
        print(f"[DEBUG] Extracted {len(text)} characters")
        
        # Split into clauses
        print(f"[DEBUG] Splitting into clauses")
        clauses_data = contract_processor.split_clauses(text)
        print(f"[DEBUG] Found {len(clauses_data)} clauses")
        
        # Analyze with AI
        print(f"[DEBUG] Analyzing with AI")
        analysis = ai_service.analyze_contract(clauses_data)
        print(f"[DEBUG] AI analysis completed")
        
        # Save clauses
        for idx, clause_data in enumerate(analysis["clause_analyses"], 1):
            clause_id = f"CL_{contract_id}_{str(idx).zfill(3)}"
            
            # Handle category
            raw_category = clause_data.get("category", "")
            if raw_category and "|" in raw_category:
                category = raw_category.split("|")[0].strip()
            else:
                category = raw_category
            
            clause = Clause(
                id=clause_id,
                contract_id=contract_id,
                clause_number=str(clause_data["clause_number"]),
                clause_title=clause_data.get("clause_title"),
                clause_content=clause_data["clause_text"],
                position_index=idx,
                category=category,
                risk_level=RiskLevel(clause_data["risk_level"]),
                risk_score=clause_data["risk_score"],
                explanation=clause_data.get("explanation"),
                legal_references=clause_data.get("legal_references", []),
                recommendations=clause_data.get("recommendations")
            )
            db.add(clause)
        
        # Update contract with results
        contract.status = ContractStatus.completed
        contract.processing_completed_at = datetime.now(timezone.utc).replace(tzinfo=None)
        contract.total_clauses = analysis["total_clauses"]
        contract.risk_high_count = analysis["risk_high_count"]
        contract.risk_medium_count = analysis["risk_medium_count"]
        contract.risk_low_count = analysis["risk_low_count"]
        contract.overall_risk_score = analysis["overall_risk_score"]
        
        db.commit()
        
        # Performance logging
        elapsed = time.time() - start_time
        print(f"[PERFORMANCE] ✅ Contract {contract_id}: {elapsed:.1f}s ({len(clauses_data)} clauses)")
        print(f"[PERFORMANCE] Average: {elapsed/len(clauses_data):.1f}s per clause")
        
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"[ERROR] Analysis failed after {elapsed:.1f}s: {str(e)}")
        import traceback
        traceback.print_exc()
        
        db.rollback()
        contract = db.query(Contract).filter(Contract.id == contract_id).first()
        if contract:
            contract.status = ContractStatus.failed
            contract.error_message = str(e)
            db.commit()

def process_contract_background(contract_id: str, file_path: str, context: dict = None):
    """Background task để phân tích hợp đồng - chạy trong thread riêng
    
    Args:
        contract_id: Contract ID
        file_path: Path to contract file
        context: Analysis context (region, industry) for Rule Engine
    """
    from database import SessionLocal
    db = SessionLocal()
    
    # Default context if not provided
    if context is None:
        context = {"region": "vung_4", "industry": "general"}
    
    try:
        print(f"[BACKGROUND] Starting to process contract {contract_id}")
        print(f"[BACKGROUND] Context: {context}")
        
        # Get contract
        contract = db.query(Contract).filter(Contract.id == contract_id).first()
        if not contract:
            print(f"[ERROR] Contract {contract_id} not found")
            return
        
        # Update progress: Extracting text
        contract.processing_progress = 5
        contract.processing_message = "Đang trích xuất văn bản..."
        db.commit()
        
        # Extract text
        print(f"[BACKGROUND] Extracting text from {file_path}")
        text = contract_processor.extract_text(file_path)
        print(f"[BACKGROUND] Extracted {len(text)} characters")
        
        # Update progress: Splitting clauses
        contract.processing_progress = 10
        contract.processing_message = "Đang phân tách điều khoản..."
        db.commit()
        
        # Split into clauses
        print(f"[BACKGROUND] Splitting into clauses")
        clauses_data = contract_processor.split_clauses(text)
        print(f"[BACKGROUND] Found {len(clauses_data)} clauses")
        
        # Update total clauses
        contract.total_clauses = len(clauses_data)
        contract.processing_progress = 15
        contract.current_clause_index = 0
        contract.processing_message = f"Đang phân tích {len(clauses_data)} điều khoản (parallel: 2 workers)..."
        db.commit()
        
        # Analyze with AI - PARALLEL PROCESSING with progress updates
        print(f"[BACKGROUND] Analyzing with AI (Parallel: 2 workers)")
        import time
        analysis_start = time.time()
        
        # Use parallel service - processes 2 clauses at a time
        # We'll simulate progress updates by checking periodically
        import threading
        analysis_complete = False
        analysis_result = None
        analysis_error = None
        
        def run_analysis():
            nonlocal analysis_result, analysis_error, analysis_complete
            try:
                # Pass context to AI service for Rule Engine
                analysis_result = ai_service.analyze_contract(clauses_data, context=context)
                analysis_complete = True
            except Exception as e:
                analysis_error = e
                analysis_complete = True
        
        # Start analysis in thread
        analysis_thread = threading.Thread(target=run_analysis)
        analysis_thread.start()
        
        # Update progress while waiting (simulate progress based on time)
        total_clauses = len(clauses_data)
        estimated_time_per_clause = 20  # seconds (with parallel: ~20s per clause)
        estimated_total_time = (total_clauses / 2) * estimated_time_per_clause  # 2 workers
        
        while not analysis_complete:
            time.sleep(2)  # Update every 2 seconds
            elapsed = time.time() - analysis_start
            
            # Estimate progress (15% -> 90%)
            progress_range = 75  # 90 - 15
            time_progress = min(elapsed / estimated_total_time, 0.95)  # Cap at 95%
            current_progress = 15 + int(progress_range * time_progress)
            
            # Estimate current clause
            estimated_clause = min(int((elapsed / estimated_time_per_clause) * 2), total_clauses)
            
            # Refresh contract object from DB to avoid stale data
            db.expire(contract)
            db.refresh(contract)
            
            # Update contract progress
            contract.processing_progress = current_progress
            contract.current_clause_index = estimated_clause
            contract.processing_message = f"Đang phân tích điều khoản {estimated_clause}/{total_clauses} (parallel: 2 workers)..."
            
            # Commit immediately to make changes visible to other sessions
            db.commit()
            
            print(f"[PROGRESS UPDATE] {current_progress}% - Clause {estimated_clause}/{total_clauses}")
        
        # Wait for thread to complete
        analysis_thread.join()
        
        if analysis_error:
            raise analysis_error
        
        analysis = analysis_result
        
        analysis_time = time.time() - analysis_start
        print(f"[BACKGROUND] AI analysis completed in {analysis_time:.1f}s")
        print(f"[BACKGROUND] Average: {analysis_time/len(clauses_data):.1f}s per clause")
        print(f"[BACKGROUND] Speedup: ~{len(clauses_data)*40/analysis_time:.1f}x faster than sequential")
        
        # Update progress to 90% after analysis
        contract.processing_progress = 90
        contract.current_clause_index = total_clauses
        contract.processing_message = "Phân tích hoàn tất, đang lưu kết quả..."
        db.commit()
        
        # Save clauses
        for idx, clause_data in enumerate(analysis["clause_analyses"], 1):
            clause_id = f"CL_{contract_id}_{str(idx).zfill(3)}"
            
            raw_category = clause_data.get("category", "")
            if raw_category and "|" in raw_category:
                category = raw_category.split("|")[0].strip()
            else:
                category = raw_category
            
            clause = Clause(
                id=clause_id,
                contract_id=contract_id,
                clause_number=str(clause_data["clause_number"]),
                clause_title=clause_data.get("clause_title"),
                clause_content=clause_data["clause_text"],
                position_index=idx,
                category=category,
                risk_level=RiskLevel(clause_data["risk_level"]),
                risk_score=clause_data["risk_score"],
                explanation=clause_data.get("explanation"),
                legal_references=clause_data.get("legal_references", []),
                recommendations=clause_data.get("recommendations")
            )
            db.add(clause)
        
        # Update contract with results
        contract.status = ContractStatus.completed
        contract.processing_completed_at = datetime.now(timezone.utc).replace(tzinfo=None)
        contract.processing_progress = 100
        contract.processing_message = "Hoàn thành phân tích"
        contract.total_clauses = analysis["total_clauses"]
        contract.risk_high_count = analysis["risk_high_count"]
        contract.risk_medium_count = analysis["risk_medium_count"]
        contract.risk_low_count = analysis["risk_low_count"]
        contract.overall_risk_score = analysis["overall_risk_score"]
        
        db.commit()
        print(f"[BACKGROUND] Contract {contract_id} analysis completed!")
        
    except Exception as e:
        print(f"[BACKGROUND ERROR] Analysis failed: {str(e)}")
        import traceback
        traceback.print_exc()
        
        db.rollback()
        contract = db.query(Contract).filter(Contract.id == contract_id).first()
        if contract:
            contract.status = ContractStatus.failed
            contract.error_message = str(e)
            contract.processing_progress = 0
            contract.processing_message = "Phân tích thất bại"
            db.commit()
    finally:
        db.close()

@app.post("/api/contracts/upload")
async def upload_contract(
    file: UploadFile = File(...),
    region: str = Form(default="vung_4"),  # NEW: Region for minimum wage calculation
    industry: str = Form(default="general"),  # NEW: Industry for specific rules
    background_tasks: BackgroundTasks = BackgroundTasks(),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Upload contract và bắt đầu phân tích trong background
    
    Args:
        file: Contract file (PDF, DOCX, TXT)
        region: Region for minimum wage (vung_1, vung_2, vung_3, vung_4)
        industry: Industry type (general, it, manufacturing, services)
    """
    
    # Save file
    file_content = await file.read()
    file_info = contract_processor.save_file(file_content, file.filename)
    
    # Create contract record với status = processing
    # Tìm ID lớn nhất hiện có để tránh duplicate
    max_id_result = db.query(Contract.id).order_by(Contract.id.desc()).first()
    if max_id_result:
        # Extract số từ ID (C_001 -> 1)
        max_num = int(max_id_result[0].split('_')[1])
        contract_id = f"C_{str(max_num + 1).zfill(3)}"
    else:
        contract_id = "C_001"
    
    contract = Contract(
        id=contract_id,
        user_id=current_user.id,
        file_name=file_info["file_name"],
        file_path=file_info["file_path"],
        file_size=file_info["file_size"],
        file_type=file_info["file_type"],
        status=ContractStatus.processing,
        processing_started_at=datetime.now(timezone.utc).replace(tzinfo=None)
    )
    
    db.add(contract)
    db.commit()
    db.refresh(contract)
    
    print(f"[API] Contract {contract_id} created, starting background analysis...")
    print(f"[API] Context: region={region}, industry={industry}")
    
    # Thêm task vào background - KHÔNG CHẶN RESPONSE
    # Pass context for Rule Engine
    context = {"region": region, "industry": industry}
    background_tasks.add_task(process_contract_background, contract_id, file_info["file_path"], context)
    
    # Trả về ngay lập tức với contract_id để frontend polling
    return {
        "message": "Contract uploaded, analysis started in background",
        "contract_id": contract_id,
        "status": "processing",
        "file_name": file_info["file_name"]
    }

@app.get("/api/contracts/{contract_id}/status")
def get_contract_status(
    contract_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get contract processing status - dùng để polling"""
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    
    if not contract:
        raise HTTPException(status_code=404, detail="Không tìm thấy hợp đồng")
    
    if not can_view_contract(contract, current_user):
        raise HTTPException(status_code=403, detail="Bạn không có quyền xem hợp đồng này")
    
    return {
        "contract_id": contract_id,
        "status": contract.status.value,
        "file_name": contract.file_name,
        "total_clauses": contract.total_clauses,
        "processing_progress": contract.processing_progress or 0,
        "current_clause_index": contract.current_clause_index or 0,
        "processing_message": contract.processing_message,
        "risk_summary": {
            "high": contract.risk_high_count or 0,
            "medium": contract.risk_medium_count or 0,
            "low": contract.risk_low_count or 0
        } if contract.status == ContractStatus.completed else None,
        "error_message": contract.error_message if contract.status == ContractStatus.failed else None,
        "started_at": contract.processing_started_at.isoformat() if contract.processing_started_at else None,
        "completed_at": contract.processing_completed_at.isoformat() if contract.processing_completed_at else None
    }

@app.get("/api/contracts/{contract_id}/progress")
def get_contract_progress(
    contract_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get detailed progress for a contract - optimized for polling"""
    # Expire all cached objects to force fresh query from DB
    db.expire_all()
    
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    
    if not contract:
        raise HTTPException(status_code=404, detail="Không tìm thấy hợp đồng")
    
    if not can_view_contract(contract, current_user):
        raise HTTPException(status_code=403, detail="Bạn không có quyền xem hợp đồng này")
    
    # Get fresh data from database
    progress_data = {
        "contract_id": contract_id,
        "file_name": contract.file_name,
        "status": contract.status.value,
        "progress": contract.processing_progress or 0,
        "current_clause": contract.current_clause_index or 0,
        "total_clauses": contract.total_clauses or 0,
        "message": contract.processing_message or "Đang xử lý...",
        "is_complete": contract.status == ContractStatus.completed,
        "has_error": contract.status == ContractStatus.failed,
        "error_message": contract.error_message if contract.status == ContractStatus.failed else None
    }
    
    print(f"[PROGRESS ENDPOINT] Contract {contract_id}: {progress_data['progress']}% - Clause {progress_data['current_clause']}/{progress_data['total_clauses']}")
    
    return progress_data


# ==================== EXPORT ENDPOINTS ====================

from fastapi.responses import StreamingResponse
from report_generator import get_report_generator

@app.get("/api/contracts/{contract_id}/export/pdf")
def export_contract_pdf(
    contract_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Export contract analysis as PDF"""
    # Get contract
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    
    if not contract:
        raise HTTPException(status_code=404, detail="Không tìm thấy hợp đồng")
    
    if not can_view_contract(contract, current_user):
        raise HTTPException(status_code=403, detail="Bạn không có quyền xem hợp đồng này")
    
    if contract.status != ContractStatus.completed:
        raise HTTPException(status_code=400, detail="Hợp đồng chưa được phân tích xong")
    
    # Get clauses
    clauses = db.query(Clause).filter(Clause.contract_id == contract_id).order_by(Clause.clause_number).all()
    
    if not clauses:
        raise HTTPException(status_code=404, detail="Không tìm thấy điều khoản")
    
    # Generate PDF
    try:
        report_gen = get_report_generator()
        pdf_bytes = report_gen.generate_pdf(contract, clauses, current_user)
        
        # Return as streaming response
        filename = f"bao_cao_{contract.file_name.replace('.pdf', '')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
    except Exception as e:
        print(f"[ERROR] PDF export failed: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Lỗi khi tạo báo cáo PDF: {str(e)}")


@app.get("/api/contracts/{contract_id}/export/excel")
def export_contract_excel(
    contract_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Export contract analysis as Excel"""
    # Get contract
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    
    if not contract:
        raise HTTPException(status_code=404, detail="Không tìm thấy hợp đồng")
    
    if not can_view_contract(contract, current_user):
        raise HTTPException(status_code=403, detail="Bạn không có quyền xem hợp đồng này")
    
    if contract.status != ContractStatus.completed:
        raise HTTPException(status_code=400, detail="Hợp đồng chưa được phân tích xong")
    
    # Get clauses
    clauses = db.query(Clause).filter(Clause.contract_id == contract_id).order_by(Clause.clause_number).all()
    
    if not clauses:
        raise HTTPException(status_code=404, detail="Không tìm thấy điều khoản")
    
    # Generate Excel
    try:
        report_gen = get_report_generator()
        excel_bytes = report_gen.generate_excel(contract, clauses, current_user)
        
        # Return as streaming response
        filename = f"bao_cao_{contract.file_name.replace('.pdf', '')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        return StreamingResponse(
            io.BytesIO(excel_bytes),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
    except Exception as e:
        print(f"[ERROR] Excel export failed: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Lỗi khi tạo báo cáo Excel: {str(e)}")


# ==================== END EXPORT ENDPOINTS ====================

@app.get("/api/ai/health")
def check_ai_health():
    """Check if AI service is available"""
    health = ai_service.check_health()
    return {
        "status": "healthy" if health.get("overall", False) else "unavailable",
        "model": ai_service.model,
        "base_url": ai_service.base_url,
        "pipeline": health.get("pipeline", "unknown"),
        "models": health.get("models", {}),
    }

@app.post("/api/contracts/cancel-abandoned")
def cancel_abandoned_contracts(db: Session = Depends(get_db)):
    """
    Mark các contracts đang processing (nhưng không có client polling) là failed.
    Được gọi khi frontend app restart.
    """
    try:
        # Tìm contracts đang processing (bất kể thời gian - vì user đã tắt web)
        abandoned = db.query(Contract).filter(
            Contract.status == ContractStatus.processing
        ).all()
        
        count = 0
        for contract in abandoned:
            contract.status = ContractStatus.failed
            contract.error_message = "Phân tích bị ngắt do người dùng tắt trình duyệt"
            contract.processing_progress = 0
            count += 1
        
        db.commit()
        
        return {
            "success": True,
            "failed_count": count,
            "message": f"Đã đánh dấu {count} hợp đồng thất bại"
        }
    except Exception as e:
        db.rollback()
        print(f"[ERROR] Cancel abandoned failed: {e}")
        return {
            "success": False,
            "cancelled_count": 0,
            "error": str(e)
        }

# ==================== HEALTH CHECK ====================

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).replace(tzinfo=None)}

@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "LegalAI Contract Analyzer API",
        "version": "1.0.0",
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
