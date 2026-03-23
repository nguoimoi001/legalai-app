"""
Audit Service: Track all document management operations
- Log user actions
- Query audit logs with filters
- Generate audit reports
"""

from datetime import datetime
from typing import Optional, List, Dict, Tuple
from sqlalchemy.orm import Session
import logging

from models import AuditLog
from database import SessionLocal

logger = logging.getLogger(__name__)


class AuditService:
    """Service for managing audit logs"""
    
    @staticmethod
    def generate_audit_id(db: Session) -> str:
        """
        Generate unique audit log ID in format AL_001, AL_002, etc.
        
        Args:
            db: Database session
            
        Returns:
            Unique audit log ID
        """
        result = db.query(AuditLog).order_by(AuditLog.id.desc()).first()
        
        if result:
            try:
                last_num = int(result.id.split('_')[1])
                new_num = last_num + 1
            except (IndexError, ValueError):
                new_num = 1
        else:
            new_num = 1
        
        return f"AL_{new_num:03d}"
    
    @staticmethod
    def log_action(
        db: Session,
        user_id: str,
        user_email: str,
        action: str,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        details: Optional[Dict] = None,
        ip_address: Optional[str] = None
    ) -> AuditLog:
        """
        Log an action to audit log
        
        Args:
            db: Database session
            user_id: ID of user performing action
            user_email: Email of user
            action: Action type (upload_document, delete_document, etc.)
            resource_type: Type of resource (legal_document, vectorstore)
            resource_id: ID of resource
            details: Additional details as dict
            ip_address: IP address of request
            
        Returns:
            Created AuditLog object
        """
        try:
            # Generate unique ID
            audit_id = AuditService.generate_audit_id(db)
            
            # Create audit log entry
            audit_log = AuditLog(
                id=audit_id,
                user_id=user_id,
                user_email=user_email,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                details=details,
                ip_address=ip_address,
                created_at=datetime.utcnow()
            )
            
            db.add(audit_log)
            db.commit()
            db.refresh(audit_log)
            
            logger.info(f"Audit log created: {action} by {user_email} on {resource_type}/{resource_id}")
            
            return audit_log
            
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to create audit log: {str(e)}")
            raise
    
    @staticmethod
    def get_audit_logs(
        db: Session,
        skip: int = 0,
        limit: int = 50,
        user_id: Optional[str] = None,
        action: Optional[str] = None,
        resource_type: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Tuple[List[AuditLog], int]:
        """
        Get audit logs with filters
        
        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
            user_id: Filter by user ID
            action: Filter by action type
            resource_type: Filter by resource type
            start_date: Filter by start date
            end_date: Filter by end date
            
        Returns:
            Tuple of (audit logs list, total count)
        """
        query = db.query(AuditLog)
        
        # Apply filters
        if user_id:
            query = query.filter(AuditLog.user_id == user_id)
        
        if action:
            query = query.filter(AuditLog.action == action)
        
        if resource_type:
            query = query.filter(AuditLog.resource_type == resource_type)
        
        if start_date:
            query = query.filter(AuditLog.created_at >= start_date)
        
        if end_date:
            query = query.filter(AuditLog.created_at <= end_date)
        
        # Get total count
        total = query.count()
        
        # Apply pagination and ordering
        logs = query.order_by(AuditLog.created_at.desc()).offset(skip).limit(limit).all()
        
        return logs, total
    
    @staticmethod
    def get_recent_logs(db: Session, limit: int = 10) -> List[AuditLog]:
        """
        Get most recent audit logs
        
        Args:
            db: Database session
            limit: Maximum number of logs to return
            
        Returns:
            List of recent audit logs
        """
        return db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit).all()
    
    @staticmethod
    def get_user_activity(db: Session, user_id: str, limit: int = 20) -> List[AuditLog]:
        """
        Get activity logs for a specific user
        
        Args:
            db: Database session
            user_id: User ID
            limit: Maximum number of logs to return
            
        Returns:
            List of user's audit logs
        """
        return db.query(AuditLog).filter(
            AuditLog.user_id == user_id
        ).order_by(AuditLog.created_at.desc()).limit(limit).all()
    
    @staticmethod
    def get_action_count(db: Session, action: str, start_date: Optional[datetime] = None) -> int:
        """
        Get count of specific action
        
        Args:
            db: Database session
            action: Action type
            start_date: Optional start date filter
            
        Returns:
            Count of actions
        """
        query = db.query(AuditLog).filter(AuditLog.action == action)
        
        if start_date:
            query = query.filter(AuditLog.created_at >= start_date)
        
        return query.count()
    
    @staticmethod
    def get_action_summary(db: Session, start_date: Optional[datetime] = None) -> Dict[str, int]:
        """
        Get summary of all actions
        
        Args:
            db: Database session
            start_date: Optional start date filter
            
        Returns:
            Dict mapping action types to counts
        """
        from sqlalchemy import func
        query = db.query(AuditLog.action, func.count(AuditLog.id))
        
        if start_date:
            query = query.filter(AuditLog.created_at >= start_date)
        
        results = query.group_by(AuditLog.action).all()
        
        return {action: count for action, count in results}
    
    @staticmethod
    def delete_old_logs(db: Session, days: int = 90) -> int:
        """
        Delete audit logs older than specified days
        
        Args:
            db: Database session
            days: Number of days to keep
            
        Returns:
            Number of deleted logs
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        deleted = db.query(AuditLog).filter(
            AuditLog.created_at < cutoff_date
        ).delete()
        
        db.commit()
        
        logger.info(f"Deleted {deleted} audit logs older than {days} days")
        
        return deleted


# Action type constants
class AuditAction:
    """Constants for audit action types"""
    UPLOAD_DOCUMENT = "upload_document"
    DELETE_DOCUMENT = "delete_document"
    UPDATE_DOCUMENT = "update_document"
    VIEW_DOCUMENT = "view_document"
    REINDEX_VECTORSTORE = "reindex_vectorstore"
    VIEW_AUDIT_LOGS = "view_audit_logs"
    DOWNLOAD_DOCUMENT = "download_document"


# Resource type constants
class ResourceType:
    """Constants for resource types"""
    LEGAL_DOCUMENT = "legal_document"
    VECTORSTORE = "vectorstore"
    AUDIT_LOG = "audit_log"


# Convenience function to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Import timedelta for delete_old_logs
from datetime import timedelta
