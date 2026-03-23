"""
SQLAlchemy models for Dynamic Rule Management System
"""

from sqlalchemy import Column, String, DateTime, Integer, Text, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime
import enum

# =====================================================
# ENUMS
# =====================================================

class RuleType(str, enum.Enum):
    mandatory = "mandatory"
    validation = "validation"
    calculation = "calculation"
    logic = "logic"
    industry = "industry"

class RuleSeverity(str, enum.Enum):
    critical = "critical"
    high = "high"
    medium = "medium"
    low = "low"
    info = "info"

class IssueCategory(str, enum.Enum):
    legal_violation = "legal_violation"
    missing_info = "missing_info"
    unclear = "unclear"
    calculation_error = "calculation_error"
    logic_error = "logic_error"
    suggestion = "suggestion"

class ConditionType(str, enum.Enum):
    regex = "regex"
    numeric_compare = "numeric_compare"
    keyword_check = "keyword_check"
    length_check = "length_check"
    custom_function = "custom_function"

class ParameterType(str, enum.Enum):
    number = "number"
    string = "string"
    json = "json"
    boolean = "boolean"

class AuditAction(str, enum.Enum):
    created = "created"
    updated = "updated"
    deleted = "deleted"
    activated = "activated"
    deactivated = "deactivated"
    parameter_updated = "parameter_updated"

# =====================================================
# MODELS
# =====================================================

class Rule(Base):
    """Dynamic rule definition"""
    __tablename__ = "rules"
    
    rule_id = Column(String(50), primary_key=True)
    rule_name = Column(String(200), nullable=False)
    rule_type = Column(String(50), nullable=False)
    category = Column(String(50), nullable=False)
    severity = Column(String(20), nullable=False)
    issue_category = Column(String(50), nullable=False)
    
    # Rule logic
    condition_type = Column(String(50), nullable=False)
    condition_config = Column(JSONB, nullable=False)
    
    # Messages
    message_template = Column(Text, nullable=False)
    legal_reference = Column(Text)
    recommendation_template = Column(Text)
    
    # Status
    is_active = Column(Boolean, default=True)
    is_system_rule = Column(Boolean, default=False)
    
    # Metadata
    created_by = Column(String(50))  # User ID who created this rule
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_by = Column(String(50))  # User ID who last updated this rule
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Execution order
    execution_order = Column(Integer, default=100)
    
    # Description
    description = Column(Text)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "rule_id": self.rule_id,
            "rule_name": self.rule_name,
            "rule_type": self.rule_type,
            "category": self.category,
            "severity": self.severity,
            "issue_category": self.issue_category,
            "condition_type": self.condition_type,
            "condition_config": self.condition_config,
            "message_template": self.message_template,
            "legal_reference": self.legal_reference,
            "recommendation_template": self.recommendation_template,
            "is_active": self.is_active,
            "is_system_rule": self.is_system_rule,
            "execution_order": self.execution_order,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class RuleParameter(Base):
    """Configurable parameters for rules"""
    __tablename__ = "rule_parameters"
    
    param_id = Column(Integer, primary_key=True, autoincrement=True)
    param_name = Column(String(100), nullable=False, unique=True)
    param_type = Column(String(50), nullable=False)
    param_value = Column(JSONB, nullable=False)
    description = Column(Text)
    
    # Metadata
    updated_by = Column(String(50))  # User ID who last updated this parameter
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Validation
    validation_rules = Column(JSONB)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "param_id": self.param_id,
            "param_name": self.param_name,
            "param_type": self.param_type,
            "param_value": self.param_value,
            "description": self.description,
            "validation_rules": self.validation_rules,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class RuleAuditLog(Base):
    """Audit trail for rule changes"""
    __tablename__ = "rule_audit_logs"
    
    log_id = Column(Integer, primary_key=True, autoincrement=True)
    rule_id = Column(String(50))  # Can be NULL if rule is deleted
    action = Column(String(50), nullable=False)
    changed_by = Column(String(50))  # User ID who made the change
    changed_at = Column(DateTime, default=datetime.utcnow)
    old_value = Column(JSONB)
    new_value = Column(JSONB)
    change_reason = Column(Text)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "log_id": self.log_id,
            "rule_id": self.rule_id,
            "action": self.action,
            "changed_by": self.changed_by,
            "changed_at": self.changed_at.isoformat() if self.changed_at else None,
            "old_value": self.old_value,
            "new_value": self.new_value,
            "change_reason": self.change_reason,
        }
