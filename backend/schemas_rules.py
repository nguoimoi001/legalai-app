"""
Pydantic schemas for Dynamic Rule Management API
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any, List
from datetime import datetime

# =====================================================
# RULE SCHEMAS
# =====================================================

class RuleBase(BaseModel):
    """Base schema for Rule"""
    rule_name: str = Field(..., min_length=1, max_length=200)
    rule_type: str = Field(..., pattern="^(mandatory|validation|calculation|logic|industry)$")
    category: str = Field(..., min_length=1, max_length=50)
    severity: str = Field(..., pattern="^(critical|high|medium|low|info)$")
    issue_category: str = Field(..., pattern="^(legal_violation|missing_info|unclear|calculation_error|logic_error|suggestion)$")
    condition_type: str = Field(..., pattern="^(regex|numeric_compare|keyword_check|length_check|custom_function)$")
    condition_config: Dict[str, Any] = Field(...)
    message_template: str = Field(..., min_length=1)
    legal_reference: Optional[str] = None
    recommendation_template: Optional[str] = None
    execution_order: int = Field(default=100, ge=1, le=1000)
    description: Optional[str] = None


class RuleCreate(RuleBase):
    """Schema for creating a new rule"""
    rule_id: str = Field(..., min_length=1, max_length=50, pattern="^[A-Z0-9_]+$")
    is_active: bool = True
    
    @validator('rule_id')
    def validate_rule_id(cls, v):
        """Validate rule_id format"""
        if not v.isupper():
            raise ValueError('rule_id must be uppercase')
        return v


class RuleUpdate(BaseModel):
    """Schema for updating an existing rule"""
    rule_name: Optional[str] = Field(None, min_length=1, max_length=200)
    rule_type: Optional[str] = Field(None, pattern="^(mandatory|validation|calculation|logic|industry)$")
    category: Optional[str] = Field(None, min_length=1, max_length=50)
    severity: Optional[str] = Field(None, pattern="^(critical|high|medium|low|info)$")
    issue_category: Optional[str] = Field(None, pattern="^(legal_violation|missing_info|unclear|calculation_error|logic_error|suggestion)$")
    condition_type: Optional[str] = Field(None, pattern="^(regex|numeric_compare|keyword_check|length_check|custom_function)$")
    condition_config: Optional[Dict[str, Any]] = None
    message_template: Optional[str] = Field(None, min_length=1)
    legal_reference: Optional[str] = None
    recommendation_template: Optional[str] = None
    is_active: Optional[bool] = None
    execution_order: Optional[int] = Field(None, ge=1, le=1000)
    description: Optional[str] = None


class RuleResponse(RuleBase):
    """Schema for rule response"""
    rule_id: str
    is_active: bool
    is_system_rule: bool
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class RuleListResponse(BaseModel):
    """Schema for list of rules"""
    total: int
    rules: List[RuleResponse]


# =====================================================
# RULE TEST SCHEMAS
# =====================================================

class RuleTestRequest(BaseModel):
    """Schema for testing a rule"""
    text: str = Field(..., min_length=1)
    context: Optional[Dict[str, Any]] = None


class RuleTestResult(BaseModel):
    """Schema for rule test result"""
    rule_id: str
    rule_name: str
    passed: bool
    severity: Optional[str] = None
    category: Optional[str] = None
    message: Optional[str] = None
    legal_reference: Optional[str] = None
    recommendation: Optional[str] = None
    data: Optional[Dict[str, Any]] = None


class RuleTestResponse(BaseModel):
    """Schema for rule test response"""
    rule_id: str
    test_text: str
    context: Optional[Dict[str, Any]]
    results: List[RuleTestResult]


# =====================================================
# PARAMETER SCHEMAS
# =====================================================

class RuleParameterBase(BaseModel):
    """Base schema for RuleParameter"""
    param_name: str = Field(..., min_length=1, max_length=100)
    param_type: str = Field(..., pattern="^(number|string|json|boolean)$")
    param_value: Any = Field(...)
    description: Optional[str] = None
    validation_rules: Optional[Dict[str, Any]] = None


class RuleParameterCreate(RuleParameterBase):
    """Schema for creating a new parameter"""
    pass


class RuleParameterUpdate(BaseModel):
    """Schema for updating a parameter"""
    param_value: Any = Field(...)
    description: Optional[str] = None


class RuleParameterResponse(RuleParameterBase):
    """Schema for parameter response"""
    param_id: int
    updated_at: Optional[datetime]
    created_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class RuleParameterListResponse(BaseModel):
    """Schema for list of parameters"""
    total: int
    parameters: List[RuleParameterResponse]


# =====================================================
# AUDIT LOG SCHEMAS
# =====================================================

class RuleAuditLogResponse(BaseModel):
    """Schema for audit log response"""
    log_id: int
    rule_id: Optional[str]
    action: str
    changed_by: Optional[int]
    changed_at: datetime
    old_value: Optional[Dict[str, Any]]
    new_value: Optional[Dict[str, Any]]
    change_reason: Optional[str]
    
    class Config:
        from_attributes = True


class RuleAuditLogListResponse(BaseModel):
    """Schema for list of audit logs"""
    total: int
    logs: List[RuleAuditLogResponse]


# =====================================================
# BULK OPERATIONS
# =====================================================

class BulkRuleActivateRequest(BaseModel):
    """Schema for bulk activate/deactivate rules"""
    rule_ids: List[str] = Field(..., min_items=1)
    is_active: bool


class BulkRuleDeleteRequest(BaseModel):
    """Schema for bulk delete rules"""
    rule_ids: List[str] = Field(..., min_items=1)


class BulkOperationResponse(BaseModel):
    """Schema for bulk operation response"""
    success: bool
    affected_count: int
    errors: Optional[List[str]] = None


# =====================================================
# STATISTICS
# =====================================================

class RuleStatistics(BaseModel):
    """Schema for rule statistics"""
    total_rules: int
    active_rules: int
    inactive_rules: int
    system_rules: int
    custom_rules: int
    by_category: Dict[str, int]
    by_severity: Dict[str, int]
    by_type: Dict[str, int]


# =====================================================
# VALIDATION HELPERS
# =====================================================

def validate_condition_config(condition_type: str, config: Dict[str, Any]) -> bool:
    """Validate condition_config based on condition_type"""
    
    if condition_type == "regex":
        required = ["pattern"]
        return all(k in config for k in required)
    
    elif condition_type == "numeric_compare":
        required = ["compare_operator"]
        return all(k in config for k in required)
    
    elif condition_type == "keyword_check":
        # At least one of required_keywords or optional_keywords must be present
        return "required_keywords" in config or "optional_keywords" in config
    
    elif condition_type == "length_check":
        # At least one of min_length or max_length must be present
        return "min_length" in config or "max_length" in config
    
    elif condition_type == "custom_function":
        required = ["function_name"]
        return all(k in config for k in required)
    
    return False
