"""
FastAPI routes for Dynamic Rule Management
Admin endpoints for CRUD operations on rules
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from database import get_db
from auth import get_current_admin_user
from models import User
from rule_management_service import RuleManagementService
from rules.dynamic_rule_engine import DynamicRuleEngine
from schemas_rules import (
    RuleCreate, RuleUpdate, RuleResponse, RuleListResponse,
    RuleTestRequest, RuleTestResponse, RuleTestResult,
    RuleParameterCreate, RuleParameterUpdate, RuleParameterResponse, RuleParameterListResponse,
    RuleAuditLogResponse, RuleAuditLogListResponse,
    BulkRuleActivateRequest, BulkRuleDeleteRequest, BulkOperationResponse,
    RuleStatistics
)

router = APIRouter(prefix="/api/admin/rules", tags=["Admin - Rule Management"])

# Global rule engine instance (will be reloaded after changes)
_rule_engine_instance: Optional[DynamicRuleEngine] = None


def get_rule_engine(db: Session = Depends(get_db)) -> DynamicRuleEngine:
    """Get or create rule engine instance"""
    global _rule_engine_instance
    if _rule_engine_instance is None:
        _rule_engine_instance = DynamicRuleEngine(db)
    return _rule_engine_instance


def reload_rule_engine():
    """Reload rule engine after changes"""
    global _rule_engine_instance
    if _rule_engine_instance:
        _rule_engine_instance.reload()
        print("[API] Rule engine reloaded")


# =====================================================
# HEALTH CHECK (Must be before /{rule_id} route)
# =====================================================

@router.get("/health")
async def rule_engine_health(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Check rule engine health"""
    engine = get_rule_engine(db)
    
    return {
        "status": "healthy",
        "rules_loaded": len(engine.rules),
        "parameters_loaded": len(engine.parameters),
        "active_rules": sum(1 for r in engine.rules if r.is_active)
    }


# =====================================================
# RULE CRUD ENDPOINTS
# =====================================================

@router.get("/", response_model=RuleListResponse)
async def get_rules(
    active_only: bool = Query(False, description="Filter active rules only"),
    category: Optional[str] = Query(None, description="Filter by category"),
    severity: Optional[str] = Query(None, description="Filter by severity"),
    rule_type: Optional[str] = Query(None, description="Filter by rule type"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """
    Get list of rules with optional filters
    
    - **active_only**: Only return active rules
    - **category**: Filter by category (working_hours, salary, etc.)
    - **severity**: Filter by severity (critical, high, medium, low, info)
    - **rule_type**: Filter by type (mandatory, validation, calculation, logic, industry)
    """
    service = RuleManagementService(db)
    rules, total = service.get_rules(
        active_only=active_only,
        category=category,
        severity=severity,
        rule_type=rule_type,
        skip=skip,
        limit=limit
    )
    
    return RuleListResponse(
        total=total,
        rules=[RuleResponse.from_orm(rule) for rule in rules]
    )


@router.get("/{rule_id}", response_model=RuleResponse)
async def get_rule(
    rule_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Get a single rule by ID"""
    service = RuleManagementService(db)
    rule = service.get_rule_by_id(rule_id)
    
    if not rule:
        raise HTTPException(status_code=404, detail=f"Rule {rule_id} not found")
    
    return RuleResponse.from_orm(rule)


@router.post("/", response_model=RuleResponse, status_code=201)
async def create_rule(
    rule_data: RuleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """
    Create a new rule
    
    - **rule_id**: Unique identifier (uppercase, e.g., "CUSTOM001")
    - **rule_name**: Human-readable name
    - **condition_type**: Type of condition (regex, numeric_compare, keyword_check, length_check, custom_function)
    - **condition_config**: JSON configuration for the condition
    """
    service = RuleManagementService(db)
    
    try:
        rule = service.create_rule(rule_data, current_user.id)
        
        # Reload rule engine
        reload_rule_engine()
        
        return RuleResponse.from_orm(rule)
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{rule_id}", response_model=RuleResponse)
async def update_rule(
    rule_id: str,
    rule_data: RuleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """
    Update an existing rule
    
    - System rules can only be updated by superadmins
    - Only provided fields will be updated
    """
    service = RuleManagementService(db)
    
    # Check if user can update system rules
    allow_system_rule = current_user.role == "admin"  # TODO: Add superadmin role check
    
    try:
        rule = service.update_rule(rule_id, rule_data, current_user.id, allow_system_rule)
        
        # Reload rule engine
        reload_rule_engine()
        
        return RuleResponse.from_orm(rule)
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{rule_id}")
async def delete_rule(
    rule_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """
    Delete a rule (soft delete - deactivates the rule)
    
    - System rules cannot be deleted by regular admins
    """
    service = RuleManagementService(db)
    
    # Check if user can delete system rules
    allow_system_rule = current_user.role == "admin"  # TODO: Add superadmin role check
    
    try:
        service.delete_rule(rule_id, current_user.id, allow_system_rule)
        
        # Reload rule engine
        reload_rule_engine()
        
        return {"message": f"Rule {rule_id} deleted successfully"}
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch("/{rule_id}/toggle")
async def toggle_rule_active(
    rule_id: str,
    is_active: bool = Query(..., description="New active status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Toggle rule active status"""
    service = RuleManagementService(db)
    
    try:
        rule = service.toggle_rule_active(rule_id, is_active, current_user.id)
        
        # Reload rule engine
        reload_rule_engine()
        
        return {
            "message": f"Rule {rule_id} {'activated' if is_active else 'deactivated'}",
            "rule": RuleResponse.from_orm(rule)
        }
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# =====================================================
# RULE TESTING ENDPOINT
# =====================================================

@router.post("/{rule_id}/test", response_model=RuleTestResponse)
async def test_rule(
    rule_id: str,
    test_data: RuleTestRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """
    Test a rule with sample text
    
    - Useful for validating rule logic before activating
    - Returns the result of running the rule against the test text
    """
    service = RuleManagementService(db)
    rule = service.get_rule_by_id(rule_id)
    
    if not rule:
        raise HTTPException(status_code=404, detail=f"Rule {rule_id} not found")
    
    # Create temporary engine with just this rule
    engine = DynamicRuleEngine(db)
    engine.rules = [rule]
    
    # Test
    results = engine.check_clause(test_data.text, test_data.context)
    
    # Convert to response format
    test_results = []
    for result in results:
        test_results.append(RuleTestResult(**result))
    
    return RuleTestResponse(
        rule_id=rule_id,
        test_text=test_data.text,
        context=test_data.context,
        results=test_results
    )


# =====================================================
# PARAMETER ENDPOINTS
# =====================================================

@router.get("/parameters/", response_model=RuleParameterListResponse)
async def get_parameters(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Get list of rule parameters"""
    service = RuleManagementService(db)
    params, total = service.get_parameters(skip=skip, limit=limit)
    
    return RuleParameterListResponse(
        total=total,
        parameters=[RuleParameterResponse.from_orm(p) for p in params]
    )


@router.get("/parameters/{param_name}", response_model=RuleParameterResponse)
async def get_parameter(
    param_name: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Get a single parameter by name"""
    service = RuleManagementService(db)
    param = service.get_parameter_by_name(param_name)
    
    if not param:
        raise HTTPException(status_code=404, detail=f"Parameter {param_name} not found")
    
    return RuleParameterResponse.from_orm(param)


@router.post("/parameters/", response_model=RuleParameterResponse, status_code=201)
async def create_parameter(
    param_data: RuleParameterCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Create a new parameter"""
    service = RuleManagementService(db)
    
    try:
        param = service.create_parameter(param_data, current_user.id)
        
        # Reload rule engine
        reload_rule_engine()
        
        return RuleParameterResponse.from_orm(param)
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/parameters/{param_name}", response_model=RuleParameterResponse)
async def update_parameter(
    param_name: str,
    param_data: RuleParameterUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """
    Update a parameter value
    
    - Changes take effect immediately after reload
    - All rules using this parameter will use the new value
    """
    service = RuleManagementService(db)
    
    try:
        param = service.update_parameter(param_name, param_data, current_user.id)
        
        # Reload rule engine
        reload_rule_engine()
        
        return RuleParameterResponse.from_orm(param)
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# =====================================================
# AUDIT LOG ENDPOINTS
# =====================================================

@router.get("/audit-logs/", response_model=RuleAuditLogListResponse)
async def get_audit_logs(
    rule_id: Optional[str] = Query(None, description="Filter by rule ID"),
    action: Optional[str] = Query(None, description="Filter by action"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Get audit logs for rule changes"""
    service = RuleManagementService(db)
    logs, total = service.get_audit_logs(
        rule_id=rule_id,
        action=action,
        skip=skip,
        limit=limit
    )
    
    return RuleAuditLogListResponse(
        total=total,
        logs=[RuleAuditLogResponse.from_orm(log) for log in logs]
    )


# =====================================================
# STATISTICS ENDPOINT
# =====================================================

@router.get("/statistics/", response_model=RuleStatistics)
async def get_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Get rule statistics"""
    service = RuleManagementService(db)
    stats = service.get_statistics()
    
    return RuleStatistics(**stats)


# =====================================================
# BULK OPERATIONS
# =====================================================

@router.post("/bulk/activate", response_model=BulkOperationResponse)
async def bulk_activate_rules(
    request: BulkRuleActivateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Bulk activate/deactivate rules"""
    service = RuleManagementService(db)
    
    affected, errors = service.bulk_activate(
        request.rule_ids,
        request.is_active,
        current_user.id
    )
    
    # Reload rule engine
    if affected > 0:
        reload_rule_engine()
    
    return BulkOperationResponse(
        success=len(errors) == 0,
        affected_count=affected,
        errors=errors if errors else None
    )


@router.post("/bulk/delete", response_model=BulkOperationResponse)
async def bulk_delete_rules(
    request: BulkRuleDeleteRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Bulk delete rules"""
    service = RuleManagementService(db)
    
    # Check if user can delete system rules
    allow_system_rule = current_user.role == "admin"  # TODO: Add superadmin role check
    
    affected, errors = service.bulk_delete(
        request.rule_ids,
        current_user.id,
        allow_system_rule
    )
    
    # Reload rule engine
    if affected > 0:
        reload_rule_engine()
    
    return BulkOperationResponse(
        success=len(errors) == 0,
        affected_count=affected,
        errors=errors if errors else None
    )
