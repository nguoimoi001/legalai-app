"""
Audit Decorator - Automatically log actions
Decorator để tự động ghi audit log cho các API endpoints
"""

from functools import wraps
from typing import Optional, Callable
from fastapi import Request
from sqlalchemy.orm import Session

from audit_service import AuditService
from models import User


def audit_log(
    action: str,
    resource_type: Optional[str] = None,
    get_resource_id: Optional[Callable] = None,
    get_details: Optional[Callable] = None
):
    """
    Decorator để tự động log audit cho API endpoints
    
    Args:
        action: Action name (e.g., "upload_contract", "delete_user")
        resource_type: Resource type (e.g., "contract", "user")
        get_resource_id: Function to extract resource_id from args/kwargs
        get_details: Function to extract additional details from args/kwargs
    
    Example:
        @audit_log("upload_contract", "contract", 
                   get_resource_id=lambda result: result.get("contract_id"))
        def upload_contract(...):
            ...
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Execute function
            result = await func(*args, **kwargs) if asyncio.iscoroutinefunction(func) else func(*args, **kwargs)
            
            # Extract dependencies
            db: Session = kwargs.get('db')
            current_user: User = kwargs.get('current_user')
            request: Request = kwargs.get('request')
            
            if db and current_user:
                # Extract resource_id
                resource_id = None
                if get_resource_id:
                    resource_id = get_resource_id(result, *args, **kwargs)
                
                # Extract details
                details = {}
                if get_details:
                    details = get_details(result, *args, **kwargs)
                
                # Get IP address
                ip_address = None
                if request:
                    ip_address = request.client.host if request.client else None
                
                # Log action
                try:
                    AuditService.log_action(
                        db=db,
                        user_id=current_user.id,
                        user_email=current_user.email,
                        action=action,
                        resource_type=resource_type,
                        resource_id=resource_id,
                        details=details,
                        ip_address=ip_address
                    )
                except Exception as e:
                    # Don't fail the request if audit logging fails
                    print(f"[AUDIT ERROR] Failed to log action: {e}")
            
            return result
        
        return wrapper
    return decorator


# Import asyncio for coroutine check
import asyncio
