"""
Audit Helper - Simple helper functions for audit logging
"""

from typing import Optional, Dict
from sqlalchemy.orm import Session
from fastapi import Request

from audit_service import AuditService
from models import User


def log_contract_action(
    db: Session,
    user: User,
    action: str,
    contract_id: Optional[str] = None,
    details: Optional[Dict] = None,
    request: Optional[Request] = None
):
    """
    Log contract-related action
    
    Args:
        db: Database session
        user: Current user
        action: Action name (upload_contract, delete_contract, view_contract, etc.)
        contract_id: Contract ID
        details: Additional details
        request: FastAPI request object (for IP address)
    """
    ip_address = None
    if request and hasattr(request, 'client') and request.client:
        ip_address = request.client.host
    
    AuditService.log_action(
        db=db,
        user_id=user.id,
        user_email=user.email,
        action=action,
        resource_type="contract",
        resource_id=contract_id,
        details=details or {},
        ip_address=ip_address
    )


def log_user_action(
    db: Session,
    user: User,
    action: str,
    target_user_id: Optional[str] = None,
    details: Optional[Dict] = None,
    request: Optional[Request] = None
):
    """
    Log user management action
    
    Args:
        db: Database session
        user: Current user (admin)
        action: Action name (create_user, delete_user, update_user, etc.)
        target_user_id: Target user ID
        details: Additional details
        request: FastAPI request object
    """
    ip_address = None
    if request and hasattr(request, 'client') and request.client:
        ip_address = request.client.host
    
    AuditService.log_action(
        db=db,
        user_id=user.id,
        user_email=user.email,
        action=action,
        resource_type="user",
        resource_id=target_user_id,
        details=details or {},
        ip_address=ip_address
    )


def log_auth_action(
    db: Session,
    user: User,
    action: str,
    details: Optional[Dict] = None,
    request: Optional[Request] = None
):
    """
    Log authentication action
    
    Args:
        db: Database session
        user: User
        action: Action name (login, logout, password_change, etc.)
        details: Additional details
        request: FastAPI request object
    """
    ip_address = None
    if request and hasattr(request, 'client') and request.client:
        ip_address = request.client.host
    
    AuditService.log_action(
        db=db,
        user_id=user.id,
        user_email=user.email,
        action=action,
        resource_type="auth",
        resource_id=None,
        details=details or {},
        ip_address=ip_address
    )


def log_system_action(
    db: Session,
    user: User,
    action: str,
    details: Optional[Dict] = None,
    request: Optional[Request] = None
):
    """
    Log system configuration action
    
    Args:
        db: Database session
        user: Admin user
        action: Action name (update_config, change_llm_mode, etc.)
        details: Additional details
        request: FastAPI request object
    """
    ip_address = None
    if request and hasattr(request, 'client') and request.client:
        ip_address = request.client.host
    
    AuditService.log_action(
        db=db,
        user_id=user.id,
        user_email=user.email,
        action=action,
        resource_type="system",
        resource_id=None,
        details=details or {},
        ip_address=ip_address
    )
