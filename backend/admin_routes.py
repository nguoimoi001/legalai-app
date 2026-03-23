"""
LegalAI Admin Routes - Các API dành cho Admin
Bao gồm:
- Quản lý Văn bản Pháp luật (Knowledge Base)
- Quản lý Người dùng nâng cao
- Cấu hình Hệ thống
- Thống kê nâng cao
"""

import os
import json
import shutil
from datetime import datetime, timedelta
from typing import List, Optional
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from pydantic import BaseModel

from database import get_db
from models import User, Contract, Clause, ContractStatus, RiskLevel, UserRole
from auth import get_current_active_user, get_password_hash
from permissions import require_admin

# ==================== CONFIG ====================

LEGAL_DOCS_PATH = Path("../Data/legal_docs_txt/luat_phap_ly_2026")
VECTOR_STORE_PATH = Path("../Data/luat_vectorstore")
ALLOWED_EXTENSIONS = {".txt", ".pdf", ".docx", ".doc"}

# ==================== ROUTER ====================

router = APIRouter(prefix="/api/admin", tags=["Admin"])


# ==================== SCHEMAS ====================

class LegalDocResponse(BaseModel):
    id: str
    filename: str
    file_size: int
    upload_date: str
    status: str

class LegalDocsListResponse(BaseModel):
    total: int
    documents: List[LegalDocResponse]
    vectorstore_status: str
    last_indexed: Optional[str]

class UserAdminResponse(BaseModel):
    id: str
    username: str
    email: str
    full_name: Optional[str]
    role: str
    is_active: bool
    created_at: str
    last_login: Optional[str]
    contract_count: int

class SystemConfigResponse(BaseModel):
    llm_mode: str  # "local" or "cloud"
    ollama_url: str
    ollama_status: str
    groq_status: str
    vectorstore_status: str
    vectorstore_doc_count: int
    database_status: str

class DashboardStatsResponse(BaseModel):
    total_contracts: int
    contracts_today: int
    contracts_this_week: int
    contracts_this_month: int
    risk_distribution: dict
    top_risk_clauses: List[dict]
    avg_processing_time: float
    contracts_by_day: List[dict]


# ==================== 1. QUẢN LÝ VĂN BẢN PHÁP LUẬT ====================

@router.get("/legal-docs", response_model=LegalDocsListResponse)
async def list_legal_documents(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Lấy danh sách văn bản pháp luật đã upload"""
    from audit_service import AuditService
    
    documents = []
    
    # Đảm bảo folder tồn tại
    LEGAL_DOCS_PATH.mkdir(parents=True, exist_ok=True)
    
    # Scan folder
    for file_path in LEGAL_DOCS_PATH.glob("*"):
        if file_path.is_file() and file_path.suffix.lower() in ALLOWED_EXTENSIONS:
            stat = file_path.stat()
            documents.append(LegalDocResponse(
                id=file_path.stem,
                filename=file_path.name,
                file_size=stat.st_size,
                upload_date=datetime.fromtimestamp(stat.st_mtime).isoformat(),
                status="indexed" if VECTOR_STORE_PATH.exists() else "pending"
            ))
    
    # Check vectorstore status
    vectorstore_status = "ready" if VECTOR_STORE_PATH.exists() else "not_created"
    last_indexed = None
    if VECTOR_STORE_PATH.exists():
        index_file = VECTOR_STORE_PATH / "index.faiss"
        if index_file.exists():
            last_indexed = datetime.fromtimestamp(index_file.stat().st_mtime).isoformat()
    
    # Log action
    AuditService.log_action(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="view_legal_documents",
        resource_type="legal_document",
        details={"total_documents": len(documents)}
    )
    
    return LegalDocsListResponse(
        total=len(documents),
        documents=documents,
        vectorstore_status=vectorstore_status,
        last_indexed=last_indexed
    )


@router.get("/legal-docs/{doc_id}")
async def get_legal_document(
    doc_id: str,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Lấy chi tiết văn bản pháp luật"""
    from audit_service import AuditService
    
    # Tìm file
    found_file = None
    for file_path in LEGAL_DOCS_PATH.glob(f"{doc_id}.*"):
        if file_path.is_file():
            found_file = file_path
            break
    
    if not found_file:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Get file stats
    stat = found_file.stat()
    
    # Read text content (first 5000 chars for preview)
    try:
        with open(found_file, "r", encoding="utf-8") as f:
            text_content = f.read()
            text_preview = text_content[:5000] if len(text_content) > 5000 else text_content
    except Exception as e:
        text_preview = f"Error reading file: {str(e)}"
        text_content = ""
    
    # Log action
    AuditService.log_action(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="view_legal_document",
        resource_type="legal_document",
        resource_id=doc_id
    )
    
    return {
        "id": doc_id,
        "filename": found_file.name,
        "file_path": str(found_file),
        "file_size": stat.st_size,
        "text_length": len(text_content),
        "text_preview": text_preview,
        "upload_date": datetime.fromtimestamp(stat.st_mtime).isoformat(),
        "last_modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
        "status": "indexed" if VECTOR_STORE_PATH.exists() else "pending"
    }


@router.post("/legal-docs/upload")
async def upload_legal_document(
    file: UploadFile = File(...),
    description: str = Form(default=""),
    background_tasks: BackgroundTasks = None,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Upload văn bản pháp luật mới"""
    from audit_service import AuditService
    
    # Validate file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # Đảm bảo folder tồn tại
    LEGAL_DOCS_PATH.mkdir(parents=True, exist_ok=True)
    
    # Save file
    file_path = LEGAL_DOCS_PATH / file.filename
    
    try:
        content = await file.read()
        
        # Nếu là PDF/DOCX, convert sang TXT
        if file_ext == ".pdf":
            text_content = extract_text_from_pdf(content)
            file_path = file_path.with_suffix(".txt")
        elif file_ext in [".docx", ".doc"]:
            text_content = extract_text_from_docx(content)
            file_path = file_path.with_suffix(".txt")
        else:
            text_content = content.decode("utf-8")
        
        # Save as TXT
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(text_content)
        
        # Log action
        AuditService.log_action(
            db=db,
            user_id=current_user.id,
            user_email=current_user.email,
            action="upload_legal_document",
            resource_type="legal_document",
            resource_id=file_path.stem,
            details={
                "filename": file.filename,
                "saved_as": file_path.name,
                "size": len(text_content),
                "description": description
            }
        )
        
        return {
            "success": True,
            "message": f"Đã upload: {file.filename}",
            "saved_as": file_path.name,
            "size": len(text_content),
            "note": "Chạy Re-index để cập nhật VectorStore"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.delete("/legal-docs/{doc_id}")
async def delete_legal_document(
    doc_id: str,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Xóa văn bản pháp luật"""
    from audit_service import AuditService
    
    # Tìm file
    found = False
    deleted_filename = None
    for file_path in LEGAL_DOCS_PATH.glob(f"{doc_id}.*"):
        deleted_filename = file_path.name
        file_path.unlink()
        found = True
    
    if not found:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Log action
    AuditService.log_action(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="delete_legal_document",
        resource_type="legal_document",
        resource_id=doc_id,
        details={"filename": deleted_filename}
    )
    
    return {
        "success": True,
        "message": f"Đã xóa: {doc_id}",
        "note": "Chạy Re-index để cập nhật VectorStore"
    }


@router.post("/legal-docs/reindex")
async def reindex_vectorstore(
    background_tasks: BackgroundTasks,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Re-index toàn bộ văn bản pháp luật vào VectorStore"""
    from audit_service import AuditService
    from vectorstore_service import VectorStoreService
    
    # Check if re-index already in progress
    if VectorStoreService.is_reindex_in_progress(db):
        raise HTTPException(
            status_code=409,
            detail="Re-index already in progress. Please wait for it to complete."
        )
    
    # Create reindex task
    task_id = VectorStoreService.create_reindex_task(db)
    
    # Add background task
    background_tasks.add_task(run_reindex_task, task_id, db)
    
    # Log action
    AuditService.log_action(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="reindex_vectorstore",
        resource_type="vectorstore",
        resource_id=task_id,
        details={"status": "started"}
    )
    
    return {
        "success": True,
        "message": "Đang re-index VectorStore trong background...",
        "status": "processing",
        "task_id": task_id
    }


@router.get("/legal-docs/reindex/progress/{task_id}")
async def get_reindex_progress(
    task_id: str,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Lấy tiến độ re-indexing.
    Dùng để polling từ frontend.
    """
    from vectorstore_service import VectorStoreService
    
    progress = VectorStoreService.get_reindex_progress(db, task_id)
    
    if not progress:
        raise HTTPException(status_code=404, detail="Reindex task not found")
    
    return progress


@router.post("/legal-docs/ensure-vectorstore")
async def ensure_vectorstore_endpoint(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Kiểm tra và tạo VectorStore nếu chưa tồn tại.
    Endpoint này cho phép admin trigger auto-recovery từ UI.
    """
    from ai_service_v2 import LegalAIService
    from audit_service import AuditService
    
    result = LegalAIService.ensure_vectorstore()
    
    # Log action
    AuditService.log_action(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="ensure_vectorstore",
        resource_type="vectorstore",
        details={
            "success": result["success"],
            "action": result.get("action", "unknown")
        }
    )
    
    if result["success"]:
        return {
            "success": True,
            "message": result["message"],
            "action": result["action"],
            "details": result.get("output", "")
        }
    else:
        raise HTTPException(
            status_code=500,
            detail={
                "message": result["message"],
                "error": result.get("error", "Unknown error")
            }
        )


@router.get("/legal-docs/vectorstore-status")
async def get_vectorstore_status(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Lấy thông tin chi tiết về VectorStore status.
    Dùng để hiển thị trong Admin UI.
    """
    from audit_service import AuditService
    
    vs_path = VECTOR_STORE_PATH
    
    status = {
        "exists": vs_path.exists(),
        "path": str(vs_path.resolve()),
        "faiss_ready": (vs_path / "index.faiss").exists() if vs_path.exists() else False,
        "bm25_ready": (vs_path / "bm25_data.pkl").exists() if vs_path.exists() else False,
        "metadata": None,
        "health": "unknown"
    }
    
    if vs_path.exists():
        # Read metadata
        meta_file = vs_path / "metadata.json"
        if meta_file.exists():
            try:
                import json
                status["metadata"] = json.loads(meta_file.read_text(encoding="utf-8"))
            except Exception as e:
                status["metadata_error"] = str(e)
        
        # Determine health
        if status["faiss_ready"] and status["bm25_ready"]:
            status["health"] = "healthy"
        elif status["faiss_ready"] or status["bm25_ready"]:
            status["health"] = "partial"
        else:
            status["health"] = "error"
    else:
        status["health"] = "not_created"
    
    # Log action
    AuditService.log_action(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="view_vectorstore_status",
        resource_type="vectorstore",
        details={"health": status["health"]}
    )
    
    return status



def run_reindex_task():
    """Background task để re-index"""
    try:
        print("[Re-index] Starting...")
        
        from langchain_community.document_loaders import DirectoryLoader, TextLoader
        from langchain.text_splitter import RecursiveCharacterTextSplitter
        from langchain_community.embeddings import HuggingFaceEmbeddings
        from langchain_community.vectorstores import FAISS
        
        # Load documents
        print(f"[Re-index] Loading from {LEGAL_DOCS_PATH}")
        loader = DirectoryLoader(
            str(LEGAL_DOCS_PATH),
            glob="**/*.txt",
            loader_cls=TextLoader,
            loader_kwargs={'encoding': 'utf-8'}
        )
        documents = loader.load()
        print(f"[Re-index] Loaded {len(documents)} documents")
        
        if len(documents) == 0:
            print("[Re-index] No documents found!")
            return
        
        # Split into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=100
        )
        chunks = text_splitter.split_documents(documents)
        print(f"[Re-index] Created {len(chunks)} chunks")
        
        # Create embeddings
        embeddings = HuggingFaceEmbeddings(
            model_name="bkai-foundation-models/vietnamese-bi-encoder",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        
        # Remove old vectorstore
        if VECTOR_STORE_PATH.exists():
            shutil.rmtree(VECTOR_STORE_PATH)
            print("[Re-index] Removed old vectorstore")
        
        # Create new vectorstore
        vectorstore = FAISS.from_documents(chunks, embeddings)
        vectorstore.save_local(str(VECTOR_STORE_PATH))
        
        print(f"[Re-index] ✅ Complete! Saved to {VECTOR_STORE_PATH}")
        
    except Exception as e:
        print(f"[Re-index] ❌ Error: {e}")


def extract_text_from_pdf(content: bytes) -> str:
    """Extract text from PDF"""
    try:
        import PyPDF2
        import io
        
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(content))
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text
    except ImportError:
        raise HTTPException(status_code=500, detail="PyPDF2 not installed. Run: pip install PyPDF2")


def extract_text_from_docx(content: bytes) -> str:
    """Extract text from DOCX"""
    try:
        from docx import Document
        import io
        
        doc = Document(io.BytesIO(content))
        text = "\n".join([para.text for para in doc.paragraphs])
        return text
    except ImportError:
        raise HTTPException(status_code=500, detail="python-docx not installed. Run: pip install python-docx")


# ==================== 2. QUẢN LÝ NGƯỜI DÙNG NÂNG CAO ====================

@router.get("/users", response_model=List[UserAdminResponse])
async def list_all_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Lấy danh sách tất cả users với thống kê"""
    users = db.query(User).all()
    
    result = []
    for user in users:
        contract_count = db.query(Contract).filter(Contract.user_id == user.id).count()
        result.append(UserAdminResponse(
            id=user.id,
            username=user.email,  # Use email as username since User model doesn't have username
            email=user.email,
            full_name=user.full_name,
            role=user.role.value,
            is_active=user.is_active,
            created_at=user.created_at.isoformat() if user.created_at else "",
            last_login=user.last_login.isoformat() if user.last_login else None,
            contract_count=contract_count
        ))
    
    return result


@router.post("/users/{user_id}/reset-password")
async def reset_user_password(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Reset mật khẩu user về mật khẩu tạm"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Tạo mật khẩu tạm
    import secrets
    temp_password = secrets.token_urlsafe(8)
    
    user.hashed_password = get_password_hash(temp_password)
    db.commit()
    
    return {
        "success": True,
        "message": f"Đã reset mật khẩu cho {user.email}",
        "temp_password": temp_password,
        "note": "Gửi mật khẩu này cho user và yêu cầu đổi ngay"
    }


@router.post("/users/{user_id}/toggle-active")
async def toggle_user_active(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Khóa/Mở khóa tài khoản user"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Không thể khóa tài khoản của chính mình")
    
    user.is_active = not user.is_active
    db.commit()
    
    status = "đã mở khóa" if user.is_active else "đã khóa"
    return {
        "success": True,
        "message": f"Tài khoản {user.email} {status}",
        "is_active": user.is_active
    }


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: str,
    delete_contracts: bool = False,
    reason: str = "",
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Xóa user (tuân thủ PDPD - quyền được xóa dữ liệu)"""
    from audit_service import AuditService
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Không thể xóa tài khoản của chính mình")
    
    # Xử lý hợp đồng của user
    contracts = db.query(Contract).filter(Contract.user_id == user.id).all()
    
    if delete_contracts:
        for contract in contracts:
            # Xóa clauses
            db.query(Clause).filter(Clause.contract_id == contract.id).delete()
            # Xóa file
            if contract.file_path and os.path.exists(contract.file_path):
                os.remove(contract.file_path)
            db.delete(contract)
    else:
        # Chuyển hợp đồng sang anonymous
        for contract in contracts:
            contract.user_id = None
    
    # Log deletion for compliance
    AuditService.log_action(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="delete_user_by_admin",
        resource_type="user",
        resource_id=user_id,
        details={
            "deleted_user_email": user.email,
            "deleted_user_full_name": user.full_name,
            "contracts_count": len(contracts),
            "contracts_deleted": delete_contracts,
            "reason": reason or "admin_action"
        }
    )
    
    user_email = user.email
    db.delete(user)
    db.commit()
    
    return {
        "success": True,
        "message": f"Đã xóa user {user_email}",
        "contracts_affected": len(contracts),
        "contracts_deleted": delete_contracts
    }


# ==================== 3. CẤU HÌNH HỆ THỐNG ====================

@router.get("/system/config", response_model=SystemConfigResponse)
async def get_system_config(
    current_user: User = Depends(require_admin)
):
    """Lấy cấu hình hệ thống hiện tại"""
    import requests
    from ai_service_v2 import Config
    
    # Check Ollama
    ollama_status = "unknown"
    try:
        resp = requests.get(f"{Config.OLLAMA_BASE_URL}/api/tags", timeout=3)
        ollama_status = "healthy" if resp.status_code == 200 else "error"
    except:
        ollama_status = "unavailable"
    
    # Check Groq
    groq_status = "unknown"
    if Config.GROQ_API_KEY:
        try:
            resp = requests.get(
                "https://api.groq.com/openai/v1/models",
                headers={"Authorization": f"Bearer {Config.GROQ_API_KEY}"},
                timeout=3
            )
            groq_status = "healthy" if resp.status_code == 200 else "error"
        except:
            groq_status = "unavailable"
    else:
        groq_status = "not_configured"
    
    # Check VectorStore
    vectorstore_status = "ready" if VECTOR_STORE_PATH.exists() else "not_created"
    vectorstore_doc_count = 0
    if VECTOR_STORE_PATH.exists():
        # Đếm số chunks (ước tính)
        index_file = VECTOR_STORE_PATH / "index.faiss"
        if index_file.exists():
            vectorstore_doc_count = int(index_file.stat().st_size / 1000)  # Rough estimate
    
    return SystemConfigResponse(
        llm_mode="cloud" if Config.USE_CLOUD_LLM else "local",
        ollama_url=Config.OLLAMA_BASE_URL,
        ollama_status=ollama_status,
        groq_status=groq_status,
        vectorstore_status=vectorstore_status,
        vectorstore_doc_count=vectorstore_doc_count,
        database_status="healthy"
    )


@router.post("/system/config")
async def update_system_config(
    llm_mode: str = Form(default=None),
    groq_api_key: str = Form(default=None),
    current_user: User = Depends(require_admin)
):
    """Cập nhật cấu hình hệ thống"""
    # Đọc file .env hiện tại
    env_path = Path(".env")
    env_vars = {}
    
    if env_path.exists():
        with open(env_path, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    env_vars[key] = value
    
    # Update values
    if llm_mode:
        env_vars["USE_CLOUD_LLM"] = "true" if llm_mode == "cloud" else "false"
    
    if groq_api_key:
        env_vars["GROQ_API_KEY"] = groq_api_key
    
    # Write back
    with open(env_path, "w") as f:
        for key, value in env_vars.items():
            f.write(f"{key}={value}\n")
    
    return {
        "success": True,
        "message": "Đã cập nhật cấu hình. Restart server để áp dụng.",
        "restart_required": True
    }


@router.get("/system/health")
async def system_health_check(
    current_user: User = Depends(require_admin)
):
    """Kiểm tra sức khỏe toàn hệ thống"""
    from ai_service_v2 import get_ai_service
    
    service = get_ai_service()
    health = service.check_health()
    
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "overall": health["overall"],
        "mode": health["mode"],
        "components": health["models"]
    }


# ==================== 4. THỐNG KÊ NÂNG CAO ====================

@router.get("/stats/dashboard", response_model=DashboardStatsResponse)
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Lấy thống kê chi tiết cho dashboard"""
    now = datetime.utcnow()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # Tổng số hợp đồng
    total_contracts = db.query(Contract).count()
    
    # Hợp đồng hôm nay
    contracts_today = db.query(Contract).filter(
        Contract.uploaded_at >= today
    ).count()
    
    # Hợp đồng tuần này
    contracts_this_week = db.query(Contract).filter(
        Contract.uploaded_at >= week_ago
    ).count()
    
    # Hợp đồng tháng này
    contracts_this_month = db.query(Contract).filter(
        Contract.uploaded_at >= month_ago
    ).count()
    
    # Phân bố rủi ro từ clauses
    risk_counts = db.query(
        Clause.risk_level,
        func.count(Clause.id)
    ).group_by(Clause.risk_level).all()
    
    risk_distribution = {"low": 0, "medium": 0, "high": 0}
    for risk_level, count in risk_counts:
        if risk_level:
            risk_distribution[risk_level.value] = count
    
    # Top điều khoản rủi ro cao
    high_risk_clauses = db.query(Clause).filter(
        Clause.risk_level == RiskLevel.high
    ).order_by(Clause.risk_score.desc()).limit(10).all()
    
    top_risk_clauses = [
        {
            "id": c.id,
            "contract_id": c.contract_id,
            "title": c.clause_title or f"Điều {c.clause_number}",
            "content_preview": c.clause_content[:100] + "..." if len(c.clause_content) > 100 else c.clause_content,
            "risk_score": c.risk_score,
            "category": c.category
        }
        for c in high_risk_clauses
    ]
    
    # Thời gian xử lý trung bình
    completed_contracts = db.query(Contract).filter(
        Contract.status == ContractStatus.completed,
        Contract.processing_completed_at.isnot(None)
    ).all()
    
    avg_processing_time = 0
    if completed_contracts:
        processing_times = []
        for c in completed_contracts:
            if c.processing_completed_at and c.uploaded_at:
                delta = (c.processing_completed_at - c.uploaded_at).total_seconds()
                processing_times.append(delta)
        if processing_times:
            avg_processing_time = sum(processing_times) / len(processing_times)
    
    # Hợp đồng theo ngày (7 ngày gần nhất)
    contracts_by_day = []
    for i in range(7):
        day = today - timedelta(days=i)
        next_day = day + timedelta(days=1)
        count = db.query(Contract).filter(
            and_(Contract.uploaded_at >= day, Contract.uploaded_at < next_day)
        ).count()
        contracts_by_day.append({
            "date": day.strftime("%Y-%m-%d"),
            "count": count
        })
    contracts_by_day.reverse()
    
    return DashboardStatsResponse(
        total_contracts=total_contracts,
        contracts_today=contracts_today,
        contracts_this_week=contracts_this_week,
        contracts_this_month=contracts_this_month,
        risk_distribution=risk_distribution,
        top_risk_clauses=top_risk_clauses,
        avg_processing_time=avg_processing_time,
        contracts_by_day=contracts_by_day
    )


# ==================== 5. QUẢN LÝ HỢP ĐỒNG ====================

@router.get("/contracts")
async def list_all_contracts(
    skip: int = 0,
    limit: int = 50,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Lấy danh sách tất cả hợp đồng (của mọi user)"""
    query = db.query(Contract)
    
    if status:
        query = query.filter(Contract.status == ContractStatus(status))
    
    total = query.count()
    contracts = query.order_by(Contract.uploaded_at.desc()).offset(skip).limit(limit).all()
    
    result = []
    for c in contracts:
        uploader = db.query(User).filter(User.id == c.user_id).first()
        result.append({
            "id": c.id,
            "filename": c.file_name,
            "status": c.status.value,
            "uploaded_at": c.uploaded_at.isoformat() if c.uploaded_at else None,
            "uploaded_by": uploader.username if uploader else "Unknown",
            "total_clauses": c.total_clauses,
            "risk_high_count": c.risk_high_count,
            "risk_medium_count": c.risk_medium_count,
            "risk_low_count": c.risk_low_count,
            "overall_risk_score": c.overall_risk_score
        })
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "contracts": result
    }


@router.delete("/contracts/{contract_id}")
async def delete_contract_admin(
    contract_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Xóa hợp đồng (Admin only)"""
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    
    # Xóa clauses
    db.query(Clause).filter(Clause.contract_id == contract_id).delete()
    
    # Xóa file
    if contract.file_path and os.path.exists(contract.file_path):
        os.remove(contract.file_path)
    
    db.delete(contract)
    db.commit()
    
    return {"success": True, "message": f"Đã xóa hợp đồng {contract_id}"}


@router.post("/contracts/{contract_id}/reanalyze")
async def reanalyze_contract(
    contract_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Phân tích lại hợp đồng với model/luật mới"""
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    
    if not contract.file_path or not os.path.exists(contract.file_path):
        raise HTTPException(status_code=400, detail="Contract file not found")
    
    # Xóa kết quả cũ
    db.query(Clause).filter(Clause.contract_id == contract_id).delete()
    
    # Reset trạng thái
    contract.status = ContractStatus.processing
    contract.processing_completed_at = None
    contract.total_clauses = 0
    contract.risk_high_count = 0
    contract.risk_medium_count = 0
    contract.risk_low_count = 0
    contract.overall_risk_score = None
    db.commit()
    
    # Chạy phân tích lại trong background
    from main import process_contract_background
    background_tasks.add_task(process_contract_background, contract_id, contract.file_path)
    
    return {
        "success": True,
        "message": f"Đang phân tích lại hợp đồng {contract_id}",
        "status": "processing"
    }


# ==================== 6. AUDIT LOGS ====================

@router.get("/audit-logs")
async def get_audit_logs(
    skip: int = 0,
    limit: int = 50,
    user_id: Optional[str] = None,
    action: Optional[str] = None,
    resource_type: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Lấy danh sách audit logs với filters.
    
    Query Parameters:
    - skip: Số bản ghi bỏ qua (pagination)
    - limit: Số bản ghi tối đa trả về
    - user_id: Lọc theo user ID
    - action: Lọc theo action type
    - resource_type: Lọc theo resource type
    - start_date: Lọc từ ngày (ISO format)
    - end_date: Lọc đến ngày (ISO format)
    """
    from audit_service import AuditService
    
    # Parse dates if provided
    start_datetime = None
    end_datetime = None
    
    if start_date:
        try:
            start_datetime = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid start_date format. Use ISO format.")
    
    if end_date:
        try:
            end_datetime = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid end_date format. Use ISO format.")
    
    # Get logs using AuditService
    logs, total = AuditService.get_audit_logs(
        db=db,
        skip=skip,
        limit=limit,
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        start_date=start_datetime,
        end_date=end_datetime
    )
    
    # Convert to response format
    logs_data = [
        {
            "id": log.id,
            "user_id": log.user_id,
            "user_email": log.user_email,
            "action": log.action,
            "resource_type": log.resource_type,
            "resource_id": log.resource_id,
            "details": log.details,
            "ip_address": log.ip_address,
            "created_at": log.created_at.isoformat() if log.created_at else None
        }
        for log in logs
    ]
    
    # Log this action (meta-logging)
    AuditService.log_action(
        db=db,
        user_id=current_user.id,
        user_email=current_user.email,
        action="view_audit_logs",
        resource_type="audit_log",
        details={
            "filters": {
                "user_id": user_id,
                "action": action,
                "resource_type": resource_type,
                "start_date": start_date,
                "end_date": end_date
            },
            "results_count": len(logs_data)
        }
    )
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "logs": logs_data
    }


# ==================== PARALLEL PROCESSING MODE ====================

@router.get("/system/parallel-mode")
def get_parallel_mode(
    current_user: User = Depends(require_admin)
):
    """Get current parallel processing mode"""
    import os
    from dotenv import load_dotenv
    load_dotenv()
    
    mode = os.getenv("PARALLEL_MODE", "standard")
    enabled = os.getenv("ENABLE_PARALLEL_PROCESSING", "true").lower() == "true"
    
    # Get worker count from mode
    mode_map = {
        'sequential': 1,
        'standard': 2,
        'fast': 4
    }
    workers = mode_map.get(mode.lower(), 2)
    
    return {
        "enabled": enabled,
        "mode": mode,
        "workers": workers,
        "modes": [
            {
                "value": "sequential",
                "label": "Sequential (Debug mode)",
                "workers": 1,
                "speed": "~6-7 min/contract",
                "ram": "3-5 GB",
                "recommended": False
            },
            {
                "value": "standard",
                "label": "Standard (Recommended)",
                "workers": 2,
                "speed": "~3-4 min/contract",
                "ram": "3-5 GB",
                "recommended": True
            },
            {
                "value": "fast",
                "label": "Fast (Requires 16GB+ RAM)",
                "workers": 4,
                "speed": "~2 min/contract",
                "ram": "6-8 GB",
                "recommended": False
            }
        ]
    }

@router.post("/system/parallel-mode")
def update_parallel_mode(
    mode: str,
    current_user: User = Depends(require_admin)
):
    """Update parallel processing mode"""
    import os
    from pathlib import Path
    
    # Validate mode
    valid_modes = ['sequential', 'standard', 'fast']
    if mode.lower() not in valid_modes:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid mode. Must be one of: {', '.join(valid_modes)}"
        )
    
    # Update .env file
    env_path = Path(__file__).parent / '.env'
    
    if not env_path.exists():
        raise HTTPException(
            status_code=500,
            detail=".env file not found. Please create it from .env.example"
        )
    
    # Read current .env
    with open(env_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Update PARALLEL_MODE line
    updated = False
    for i, line in enumerate(lines):
        if line.startswith('PARALLEL_MODE='):
            lines[i] = f'PARALLEL_MODE={mode.lower()}\n'
            updated = True
            break
    
    # If not found, add it
    if not updated:
        lines.append(f'\nPARALLEL_MODE={mode.lower()}\n')
    
    # Write back
    with open(env_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    
    # Get worker count
    mode_map = {
        'sequential': 1,
        'standard': 2,
        'fast': 4
    }
    workers = mode_map.get(mode.lower(), 2)
    
    # Log audit
    from audit_service import log_audit
    log_audit(
        db=next(get_db()),
        user_id=current_user.id,
        action="update_parallel_mode",
        resource_type="system_config",
        resource_id="parallel_mode",
        details={
            "old_mode": os.getenv("PARALLEL_MODE", "standard"),
            "new_mode": mode.lower(),
            "workers": workers
        }
    )
    
    return {
        "success": True,
        "mode": mode.lower(),
        "workers": workers,
        "message": f"Parallel mode updated to '{mode}' ({workers} workers). Please restart backend to apply changes."
    }
