# ============================================================================
# Role-Based Access Control (RBAC) for LegalAI
# ============================================================================

from fastapi import HTTPException, status, Depends
from sqlalchemy.orm import Session
from typing import List
from functools import wraps

from models import User
from auth import get_current_active_user

# ============================================================================
# Role Definitions
# ============================================================================

class UserRole:
    ADMIN = "admin"
    LEGAL_COUNSEL = "legal_counsel"
    HR_MANAGER = "hr_manager"
    VIEWER = "viewer"

# ============================================================================
# Permission Checker Functions
# ============================================================================

def require_role(allowed_roles: List[str]):
    """
    Decorator to check if user has required role
    
    Usage:
        @app.get("/api/admin/users")
        def get_users(current_user: User = Depends(require_role([UserRole.ADMIN]))):
            ...
    """
    def role_checker(current_user: User = Depends(get_current_active_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Bạn không có quyền truy cập. Yêu cầu role: {', '.join(allowed_roles)}"
            )
        return current_user
    return role_checker

def require_admin(current_user: User = Depends(get_current_active_user)):
    """Require admin role"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Chỉ admin mới có quyền truy cập"
        )
    return current_user

def require_legal_or_admin(current_user: User = Depends(get_current_active_user)):
    """Require legal counsel or admin role"""
    if current_user.role not in [UserRole.ADMIN, UserRole.LEGAL_COUNSEL]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Chỉ admin hoặc luật sư mới có quyền truy cập"
        )
    return current_user

def require_hr_or_admin(current_user: User = Depends(get_current_active_user)):
    """Require HR manager or admin role"""
    if current_user.role not in [UserRole.ADMIN, UserRole.HR_MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Chỉ admin hoặc HR manager mới có quyền truy cập"
        )
    return current_user

# ============================================================================
# Resource Permission Checkers
# ============================================================================

def can_view_contract(contract, current_user: User) -> bool:
    """Check if user can view a contract"""
    # Admin can view all
    if current_user.role == UserRole.ADMIN:
        return True
    
    # Legal counsel can view all
    if current_user.role == UserRole.LEGAL_COUNSEL:
        return True
    
    # Others can only view their own
    return contract.user_id == current_user.id

def can_edit_contract(contract, current_user: User) -> bool:
    """Check if user can edit a contract"""
    # Admin can edit all
    if current_user.role == UserRole.ADMIN:
        return True
    
    # Others can only edit their own
    return contract.user_id == current_user.id

def can_delete_contract(contract, current_user: User) -> bool:
    """Check if user can delete a contract"""
    # Only admin can delete
    if current_user.role == UserRole.ADMIN:
        return True
    
    # Owner can delete their own
    return contract.user_id == current_user.id

def can_manage_users(current_user: User) -> bool:
    """Check if user can manage other users"""
    return current_user.role == UserRole.ADMIN

def can_manage_legal_rules(current_user: User) -> bool:
    """Check if user can manage legal rules"""
    return current_user.role in [UserRole.ADMIN, UserRole.LEGAL_COUNSEL]

def can_view_all_contracts(current_user: User) -> bool:
    """Check if user can view all contracts"""
    return current_user.role in [UserRole.ADMIN, UserRole.LEGAL_COUNSEL]

def can_export_reports(current_user: User) -> bool:
    """Check if user can export reports"""
    # All authenticated users can export their own reports
    return True

# ============================================================================
# Helper Functions
# ============================================================================

def get_role_display_name(role: str) -> str:
    """Get Vietnamese display name for role"""
    role_names = {
        UserRole.ADMIN: "Quản trị viên",
        UserRole.LEGAL_COUNSEL: "Luật sư tư vấn",
        UserRole.HR_MANAGER: "Quản lý nhân sự",
        UserRole.VIEWER: "Người dùng"
    }
    return role_names.get(role, role)

def get_role_permissions(role: str) -> dict:
    """Get permissions for a role"""
    permissions = {
        UserRole.ADMIN: {
            "view_all_contracts": True,
            "edit_all_contracts": True,
            "delete_all_contracts": True,
            "manage_users": True,
            "manage_legal_rules": True,
            "view_audit_logs": True,
            "export_reports": True
        },
        UserRole.LEGAL_COUNSEL: {
            "view_all_contracts": True,
            "edit_all_contracts": False,
            "delete_all_contracts": False,
            "manage_users": False,
            "manage_legal_rules": True,
            "view_audit_logs": False,
            "export_reports": True
        },
        UserRole.HR_MANAGER: {
            "view_all_contracts": False,
            "edit_all_contracts": False,
            "delete_all_contracts": False,
            "manage_users": False,
            "manage_legal_rules": False,
            "view_audit_logs": False,
            "export_reports": True
        },
        UserRole.VIEWER: {
            "view_all_contracts": False,
            "edit_all_contracts": False,
            "delete_all_contracts": False,
            "manage_users": False,
            "manage_legal_rules": False,
            "view_audit_logs": False,
            "export_reports": True
        }
    }
    return permissions.get(role, permissions[UserRole.VIEWER])

