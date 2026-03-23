"""
Service layer for Rule Management
Handles business logic for CRUD operations on rules
"""

from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional, Dict, Any
from datetime import datetime

from models_rules import Rule, RuleParameter, RuleAuditLog
from schemas_rules import (
    RuleCreate, RuleUpdate, RuleParameterCreate, RuleParameterUpdate,
    validate_condition_config
)


class RuleManagementService:
    """Service for managing rules"""
    
    def __init__(self, db: Session):
        self.db = db
    
    # =====================================================
    # RULE CRUD OPERATIONS
    # =====================================================
    
    def get_rules(
        self,
        active_only: bool = False,
        category: Optional[str] = None,
        severity: Optional[str] = None,
        rule_type: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[List[Rule], int]:
        """Get list of rules with filters"""
        query = self.db.query(Rule)
        
        if active_only:
            query = query.filter(Rule.is_active == True)
        
        if category:
            query = query.filter(Rule.category == category)
        
        if severity:
            query = query.filter(Rule.severity == severity)
        
        if rule_type:
            query = query.filter(Rule.rule_type == rule_type)
        
        total = query.count()
        rules = query.order_by(Rule.execution_order).offset(skip).limit(limit).all()
        
        return rules, total
    
    def get_rule_by_id(self, rule_id: str) -> Optional[Rule]:
        """Get a single rule by ID"""
        return self.db.query(Rule).filter(Rule.rule_id == rule_id).first()
    
    def create_rule(self, rule_data: RuleCreate, user_id: int) -> Rule:
        """Create a new rule"""
        # Validate condition_config
        if not validate_condition_config(rule_data.condition_type, rule_data.condition_config):
            raise ValueError(f"Invalid condition_config for condition_type: {rule_data.condition_type}")
        
        # Check if rule_id already exists
        existing = self.get_rule_by_id(rule_data.rule_id)
        if existing:
            raise ValueError(f"Rule with ID {rule_data.rule_id} already exists")
        
        # Create rule
        db_rule = Rule(
            **rule_data.dict(),
            created_by=user_id,
            updated_by=user_id,
            is_system_rule=False  # Custom rules are never system rules
        )
        
        self.db.add(db_rule)
        
        # Log creation
        self._log_audit(
            rule_id=rule_data.rule_id,
            action="created",
            user_id=user_id,
            new_value=rule_data.dict()
        )
        
        self.db.commit()
        self.db.refresh(db_rule)
        
        return db_rule
    
    def update_rule(
        self,
        rule_id: str,
        rule_data: RuleUpdate,
        user_id: int,
        allow_system_rule: bool = False
    ) -> Rule:
        """Update an existing rule"""
        db_rule = self.get_rule_by_id(rule_id)
        if not db_rule:
            raise ValueError(f"Rule {rule_id} not found")
        
        # Check if system rule
        if db_rule.is_system_rule and not allow_system_rule:
            raise ValueError("Cannot update system rules without special permission")
        
        # Store old values for audit
        old_value = {
            "rule_name": db_rule.rule_name,
            "severity": db_rule.severity,
            "is_active": db_rule.is_active,
            "condition_config": db_rule.condition_config,
        }
        
        # Update fields
        update_data = rule_data.dict(exclude_unset=True)
        
        # Validate condition_config if being updated
        if "condition_config" in update_data:
            condition_type = update_data.get("condition_type", db_rule.condition_type)
            if not validate_condition_config(condition_type, update_data["condition_config"]):
                raise ValueError(f"Invalid condition_config for condition_type: {condition_type}")
        
        for key, value in update_data.items():
            setattr(db_rule, key, value)
        
        db_rule.updated_by = user_id
        db_rule.updated_at = datetime.utcnow()
        
        # Log update
        self._log_audit(
            rule_id=rule_id,
            action="updated",
            user_id=user_id,
            old_value=old_value,
            new_value=update_data
        )
        
        self.db.commit()
        self.db.refresh(db_rule)
        
        return db_rule
    
    def delete_rule(
        self,
        rule_id: str,
        user_id: int,
        allow_system_rule: bool = False
    ) -> bool:
        """Delete a rule (soft delete - just deactivate)"""
        db_rule = self.get_rule_by_id(rule_id)
        if not db_rule:
            raise ValueError(f"Rule {rule_id} not found")
        
        # Check if system rule
        if db_rule.is_system_rule and not allow_system_rule:
            raise ValueError("Cannot delete system rules")
        
        # Soft delete
        db_rule.is_active = False
        db_rule.updated_by = user_id
        db_rule.updated_at = datetime.utcnow()
        
        # Log deletion
        self._log_audit(
            rule_id=rule_id,
            action="deleted",
            user_id=user_id
        )
        
        self.db.commit()
        
        return True
    
    def toggle_rule_active(
        self,
        rule_id: str,
        is_active: bool,
        user_id: int
    ) -> Rule:
        """Toggle rule active status"""
        db_rule = self.get_rule_by_id(rule_id)
        if not db_rule:
            raise ValueError(f"Rule {rule_id} not found")
        
        old_status = db_rule.is_active
        db_rule.is_active = is_active
        db_rule.updated_by = user_id
        db_rule.updated_at = datetime.utcnow()
        
        # Log activation/deactivation
        action = "activated" if is_active else "deactivated"
        self._log_audit(
            rule_id=rule_id,
            action=action,
            user_id=user_id,
            old_value={"is_active": old_status},
            new_value={"is_active": is_active}
        )
        
        self.db.commit()
        self.db.refresh(db_rule)
        
        return db_rule
    
    # =====================================================
    # PARAMETER OPERATIONS
    # =====================================================
    
    def get_parameters(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[List[RuleParameter], int]:
        """Get list of parameters"""
        query = self.db.query(RuleParameter)
        total = query.count()
        params = query.offset(skip).limit(limit).all()
        return params, total
    
    def get_parameter_by_name(self, param_name: str) -> Optional[RuleParameter]:
        """Get a parameter by name"""
        return self.db.query(RuleParameter).filter(
            RuleParameter.param_name == param_name
        ).first()
    
    def create_parameter(
        self,
        param_data: RuleParameterCreate,
        user_id: int
    ) -> RuleParameter:
        """Create a new parameter"""
        # Check if parameter already exists
        existing = self.get_parameter_by_name(param_data.param_name)
        if existing:
            raise ValueError(f"Parameter {param_data.param_name} already exists")
        
        db_param = RuleParameter(
            **param_data.dict(),
            updated_by=user_id
        )
        
        self.db.add(db_param)
        
        # Log creation
        self._log_audit(
            rule_id=None,
            action="parameter_updated",
            user_id=user_id,
            new_value={"param_name": param_data.param_name, "param_value": param_data.param_value}
        )
        
        self.db.commit()
        self.db.refresh(db_param)
        
        return db_param
    
    def update_parameter(
        self,
        param_name: str,
        param_data: RuleParameterUpdate,
        user_id: int
    ) -> RuleParameter:
        """Update a parameter"""
        db_param = self.get_parameter_by_name(param_name)
        if not db_param:
            raise ValueError(f"Parameter {param_name} not found")
        
        old_value = db_param.param_value
        
        # Update
        db_param.param_value = param_data.param_value
        if param_data.description is not None:
            db_param.description = param_data.description
        db_param.updated_by = user_id
        db_param.updated_at = datetime.utcnow()
        
        # Log update
        self._log_audit(
            rule_id=None,
            action="parameter_updated",
            user_id=user_id,
            old_value={"param_name": param_name, "param_value": old_value},
            new_value={"param_name": param_name, "param_value": param_data.param_value}
        )
        
        self.db.commit()
        self.db.refresh(db_param)
        
        return db_param
    
    # =====================================================
    # AUDIT LOGS
    # =====================================================
    
    def get_audit_logs(
        self,
        rule_id: Optional[str] = None,
        action: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[List[RuleAuditLog], int]:
        """Get audit logs"""
        query = self.db.query(RuleAuditLog)
        
        if rule_id:
            query = query.filter(RuleAuditLog.rule_id == rule_id)
        
        if action:
            query = query.filter(RuleAuditLog.action == action)
        
        total = query.count()
        logs = query.order_by(RuleAuditLog.changed_at.desc()).offset(skip).limit(limit).all()
        
        return logs, total
    
    def _log_audit(
        self,
        rule_id: Optional[str],
        action: str,
        user_id: int,
        old_value: Optional[Dict] = None,
        new_value: Optional[Dict] = None,
        change_reason: Optional[str] = None
    ):
        """Internal method to log audit trail"""
        log = RuleAuditLog(
            rule_id=rule_id,
            action=action,
            changed_by=user_id,
            old_value=old_value,
            new_value=new_value,
            change_reason=change_reason
        )
        self.db.add(log)
    
    # =====================================================
    # STATISTICS
    # =====================================================
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get rule statistics"""
        total_rules = self.db.query(func.count(Rule.rule_id)).scalar()
        active_rules = self.db.query(func.count(Rule.rule_id)).filter(Rule.is_active == True).scalar()
        inactive_rules = total_rules - active_rules
        system_rules = self.db.query(func.count(Rule.rule_id)).filter(Rule.is_system_rule == True).scalar()
        custom_rules = total_rules - system_rules
        
        # By category
        by_category = {}
        category_counts = self.db.query(
            Rule.category,
            func.count(Rule.rule_id)
        ).group_by(Rule.category).all()
        for cat, count in category_counts:
            by_category[cat] = count
        
        # By severity
        by_severity = {}
        severity_counts = self.db.query(
            Rule.severity,
            func.count(Rule.rule_id)
        ).group_by(Rule.severity).all()
        for sev, count in severity_counts:
            by_severity[sev] = count
        
        # By type
        by_type = {}
        type_counts = self.db.query(
            Rule.rule_type,
            func.count(Rule.rule_id)
        ).group_by(Rule.rule_type).all()
        for typ, count in type_counts:
            by_type[typ] = count
        
        return {
            "total_rules": total_rules,
            "active_rules": active_rules,
            "inactive_rules": inactive_rules,
            "system_rules": system_rules,
            "custom_rules": custom_rules,
            "by_category": by_category,
            "by_severity": by_severity,
            "by_type": by_type
        }
    
    # =====================================================
    # BULK OPERATIONS
    # =====================================================
    
    def bulk_activate(
        self,
        rule_ids: List[str],
        is_active: bool,
        user_id: int
    ) -> tuple[int, List[str]]:
        """Bulk activate/deactivate rules"""
        affected = 0
        errors = []
        
        for rule_id in rule_ids:
            try:
                self.toggle_rule_active(rule_id, is_active, user_id)
                affected += 1
            except Exception as e:
                errors.append(f"{rule_id}: {str(e)}")
        
        return affected, errors
    
    def bulk_delete(
        self,
        rule_ids: List[str],
        user_id: int,
        allow_system_rule: bool = False
    ) -> tuple[int, List[str]]:
        """Bulk delete rules"""
        affected = 0
        errors = []
        
        for rule_id in rule_ids:
            try:
                self.delete_rule(rule_id, user_id, allow_system_rule)
                affected += 1
            except Exception as e:
                errors.append(f"{rule_id}: {str(e)}")
        
        return affected, errors
