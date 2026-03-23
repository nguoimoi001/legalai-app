"""Temporary script to write vectorstore_service.py"""
import os

content = '''"""
VectorStore Service: Handle VectorStore re-indexing and management
"""

import os
import json
import shutil
from datetime import datetime
from typing import Optional, Dict
from sqlalchemy.orm import Session
import logging

from models import LegalDocument, ReindexTask
from database import SessionLocal

logger = logging.getLogger(__name__)

VECTOR_STORE_PATH = os.getenv("VECTOR_STORE_PATH", "../Data/luat_vectorstore")
METADATA_FILE = os.path.join(VECTOR_STORE_PATH, "metadata.json")
FAISS_INDEX_FILE = os.path.join(VECTOR_STORE_PATH, "index.faiss")
BM25_DATA_FILE = os.path.join(VECTOR_STORE_PATH, "bm25_data.pkl")


class VectorStoreService:
    """Service for managing VectorStore operations"""
    
    @staticmethod
    def generate_task_id() -> str:
        """Generate unique task ID"""
        return f"reindex_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    @staticmethod
    def generate_reindex_id(db: Session) -> str:
        """Generate unique reindex task ID"""
        result = db.query(ReindexTask).order_by(ReindexTask.id.desc()).first()
        if result:
            try:
                last_num = int(result.id.split('_')[1])
                new_num = last_num + 1
            except (IndexError, ValueError):
                new_num = 1
        else:
            new_num = 1
        return f"RT_{new_num:03d}"
    
    @staticmethod
    def check_reindex_in_progress(db: Session) -> Optional[str]:
        """Check if re-indexing is in progress"""
        task = db.query(ReindexTask).filter(
            ReindexTask.status.in_(["pending", "in_progress"])
        ).first()
        return task.task_id if task else None
    
    @staticmethod
    def create_reindex_task(db: Session) -> str:
        """Create a new re-index task"""
        existing_task = VectorStoreService.check_reindex_in_progress(db)
        if existing_task:
            raise ValueError(f"Re-indexing already in progress: {existing_task}")
        
        task_id = VectorStoreService.generate_task_id()
        reindex_id = VectorStoreService.generate_reindex_id(db)
        total_docs = db.query(LegalDocument).count()
        
        task = ReindexTask(
            id=reindex_id,
            task_id=task_id,
            status="pending",
            progress=0,
            total_documents=total_docs,
            processed_documents=0,
            started_at=datetime.utcnow(),
            created_at=datetime.utcnow()
        )
        
        db.add(task)
        db.commit()
        db.refresh(task)
        logger.info(f"Created re-index task: {task_id}")
        return task_id
    
    @staticmethod
    def update_task_progress(db: Session, task_id: str, progress: int, 
                           processed_docs: int, current_doc: Optional[str] = None):
        """Update task progress"""
        task = db.query(ReindexTask).filter(ReindexTask.task_id == task_id).first()
        if not task:
            return
        
        task.progress = progress
        task.processed_documents = processed_docs
        task.current_document = current_doc
        task.status = "in_progress"
        db.commit()
        logger.info(f"Task {task_id}: {progress}% ({processed_docs}/{task.total_documents})")
    
    @staticmethod
    def complete_task(db: Session, task_id: str, total_chunks: int, index_size_mb: float):
        """Mark task as completed"""
        task = db.query(ReindexTask).filter(ReindexTask.task_id == task_id).first()
        if not task:
            return
        
        task.status = "completed"
        task.progress = 100
        task.completed_at = datetime.utcnow()
        task.total_chunks = total_chunks
        task.index_size_mb = index_size_mb
        
        if task.started_at:
            duration = (task.completed_at - task.started_at).total_seconds()
            task.duration_seconds = int(duration)
        
        db.commit()
        logger.info(f"Task {task_id} completed: {total_chunks} chunks, {index_size_mb:.2f} MB")
    
    @staticmethod
    def fail_task(db: Session, task_id: str, error_message: str):
        """Mark task as failed"""
        task = db.query(ReindexTask).filter(ReindexTask.task_id == task_id).first()
        if not task:
            return
        
        task.status = "failed"
        task.error_message = error_message
        task.completed_at = datetime.utcnow()
        db.commit()
        logger.error(f"Task {task_id} failed: {error_message}")
    
    @staticmethod
    def get_reindex_progress(db: Session, task_id: str) -> Optional[Dict]:
        """Get re-index progress"""
        task = db.query(ReindexTask).filter(ReindexTask.task_id == task_id).first()
        if not task:
            return None
        
        result = {
            "task_id": task.task_id,
            "status": task.status,
            "progress": task.progress,
            "total_documents": task.total_documents,
            "processed_documents": task.processed_documents,
            "current_document": task.current_document,
            "started_at": task.started_at.isoformat() if task.started_at else None,
        }
        
        if task.status == "completed":
            result.update({
                "total_chunks": task.total_chunks,
                "index_size_mb": task.index_size_mb,
                "completed_at": task.completed_at.isoformat() if task.completed_at else None,
                "duration_seconds": task.duration_seconds,
                "message": "Re-indexing completed successfully"
            })
        elif task.status == "failed":
            result.update({
                "error": task.error_message,
                "message": f"Re-indexing failed: {task.error_message}"
            })
        elif task.status == "in_progress":
            result["message"] = f"Processing document {task.processed_documents}/{task.total_documents}"
            if task.current_document:
                result["message"] += f": {task.current_document}"
        
        return result
    
    @staticmethod
    def get_vectorstore_status() -> Dict:
        """Get VectorStore status"""
        if not os.path.exists(VECTOR_STORE_PATH):
            return {
                "status": "error",
                "total_chunks": 0,
                "index_size_mb": 0.0,
                "last_indexed": None,
                "source_documents": [],
                "warnings": [],
                "error": "VectorStore not found. Click 'Create VectorStore' to initialize."
            }
        
        if not os.path.exists(FAISS_INDEX_FILE) or not os.path.exists(BM25_DATA_FILE):
            return {
                "status": "error",
                "total_chunks": 0,
                "index_size_mb": 0.0,
                "last_indexed": None,
                "source_documents": [],
                "warnings": [],
                "error": "VectorStore index files missing. Re-indexing required."
            }
        
        metadata = VectorStoreService._load_metadata()
        if not metadata:
            return {
                "status": "warning",
                "total_chunks": 0,
                "index_size_mb": 0.0,
                "last_indexed": None,
                "source_documents": [],
                "warnings": ["Metadata file missing or corrupted"],
                "error": None
            }
        
        index_size = 0
        if os.path.exists(FAISS_INDEX_FILE):
            index_size += os.path.getsize(FAISS_INDEX_FILE)
        if os.path.exists(BM25_DATA_FILE):
            index_size += os.path.getsize(BM25_DATA_FILE)
        index_size_mb = index_size / (1024 * 1024)
        
        warnings = []
        last_indexed = metadata.get("last_indexed")
        if last_indexed:
            try:
                last_indexed_dt = datetime.fromisoformat(last_indexed.replace('Z', '+00:00'))
                days_old = (datetime.utcnow() - last_indexed_dt.replace(tzinfo=None)).days
                if days_old > 7:
                    warnings.append(f"VectorStore is outdated ({days_old} days old)")
            except:
                pass
        
        status = "healthy" if not warnings else "warning"
        
        return {
            "status": status,
            "total_chunks": metadata.get("total_chunks", 0),
            "index_size_mb": round(index_size_mb, 2),
            "last_indexed": last_indexed,
            "source_documents": metadata.get("source_documents", []),
            "warnings": warnings,
            "error": None
        }
    
    @staticmethod
    def _load_metadata() -> Optional[Dict]:
        """Load metadata.json file"""
        try:
            if os.path.exists(METADATA_FILE):
                with open(METADATA_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load metadata: {str(e)}")
        return None
    
    @staticmethod
    def _save_metadata(metadata: Dict):
        """Save metadata.json file"""
        try:
            os.makedirs(VECTOR_STORE_PATH, exist_ok=True)
            with open(METADATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            logger.info("Metadata saved successfully")
        except Exception as e:
            logger.error(f"Failed to save metadata: {str(e)}")
            raise
    
    @staticmethod
    def ensure_vectorstore_exists() -> Dict:
        """Ensure VectorStore exists"""
        if os.path.exists(VECTOR_STORE_PATH) and os.path.exists(FAISS_INDEX_FILE) and os.path.exists(BM25_DATA_FILE):
            return {
                "success": True,
                "status": "exists",
                "message": "VectorStore already exists and is healthy"
            }
        
        return {
            "success": False,
            "status": "missing",
            "message": "VectorStore not found. Trigger re-indexing to create."
        }
    
    @staticmethod
    def backup_vectorstore() -> Optional[str]:
        """Create backup of current VectorStore"""
        if not os.path.exists(VECTOR_STORE_PATH):
            return None
        
        try:
            backup_path = f"{VECTOR_STORE_PATH}_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            shutil.copytree(VECTOR_STORE_PATH, backup_path)
            logger.info(f"VectorStore backed up to: {backup_path}")
            return backup_path
        except Exception as e:
            logger.error(f"Failed to backup VectorStore: {str(e)}")
            return None
    
    @staticmethod
    def restore_from_backup(backup_path: str) -> bool:
        """Restore VectorStore from backup"""
        if not os.path.exists(backup_path):
            logger.error(f"Backup not found: {backup_path}")
            return False
        
        try:
            if os.path.exists(VECTOR_STORE_PATH):
                shutil.rmtree(VECTOR_STORE_PATH)
            shutil.copytree(backup_path, VECTOR_STORE_PATH)
            logger.info(f"VectorStore restored from: {backup_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to restore VectorStore: {str(e)}")
            return False
    
    @staticmethod
    def delete_backup(backup_path: str):
        """Delete backup directory"""
        try:
            if os.path.exists(backup_path):
                shutil.rmtree(backup_path)
                logger.info(f"Backup deleted: {backup_path}")
        except Exception as e:
            logger.error(f"Failed to delete backup: {str(e)}")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
'''

with open('vectorstore_service.py', 'w', encoding='utf-8') as f:
    f.write(content)
    f.flush()
    os.fsync(f.fileno())

print("File written successfully")

# Verify
with open('vectorstore_service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
    print(f"Verified: {len(lines)} lines written")
