"""
Dynamic Rule Engine - Loads rules from database instead of hardcoded files
"""

from typing import Dict, List, Any, Optional
import re
import json
from sqlalchemy.orm import Session
from models_rules import Rule, RuleParameter

class DynamicRuleEngine:
    """
    Rule Engine that loads rules from database
    Replaces hardcoded rules with dynamic, admin-configurable rules
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.rules: List[Rule] = []
        self.parameters: Dict[str, Any] = {}
        self.load_rules()
        self.load_parameters()
    
    def load_rules(self):
        """Load active rules from database"""
        self.rules = self.db.query(Rule).filter(
            Rule.is_active == True
        ).order_by(Rule.execution_order).all()
        
        print(f"[DynamicRuleEngine] Loaded {len(self.rules)} active rules")
    
    def load_parameters(self):
        """Load parameters from database"""
        params = self.db.query(RuleParameter).all()
        
        for param in params:
            self.parameters[param.param_name] = param.param_value
        
        print(f"[DynamicRuleEngine] Loaded {len(params)} parameters")
    
    def reload(self):
        """Reload rules and parameters (call after admin changes)"""
        self.load_rules()
        self.load_parameters()
        print("[DynamicRuleEngine] Reloaded rules and parameters")
    
    def check_clause(self, clause_text: str, context: Optional[Dict] = None) -> List[Dict]:
        """
        Check clause against all active rules
        
        Args:
            clause_text: Text to check
            context: Additional context (region, industry, etc.)
        
        Returns:
            List of rule violations
        """
        results = []
        context = context or {}
        
        for rule in self.rules:
            try:
                result = self._execute_rule(rule, clause_text, context)
                if result:
                    results.append(result)
            except Exception as e:
                print(f"[DynamicRuleEngine] Error executing rule {rule.rule_id}: {e}")
        
        return results
    
    def _execute_rule(self, rule: Rule, text: str, context: Dict) -> Optional[Dict]:
        """Execute a single rule"""
        config = rule.condition_config
        condition_type = rule.condition_type
        
        # Execute based on condition type
        if condition_type == "regex":
            return self._check_regex(rule, text, config)
        
        elif condition_type == "numeric_compare":
            return self._check_numeric_compare(rule, text, config, context)
        
        elif condition_type == "keyword_check":
            return self._check_keywords(rule, text, config)
        
        elif condition_type == "length_check":
            return self._check_length(rule, text, config)
        
        elif condition_type == "custom_function":
            return self._execute_custom_function(rule, text, config, context)
        
        return None
    
    def _check_regex(self, rule: Rule, text: str, config: Dict) -> Optional[Dict]:
        """Check if text matches regex pattern"""
        pattern = config.get("pattern")
        should_match = config.get("should_match", True)
        
        if not pattern:
            return None
        
        match = re.search(pattern, text, re.IGNORECASE)
        passed = (match is not None) == should_match
        
        if not passed:
            return self._create_result(rule, False, {})
        
        return None
    
    def _check_numeric_compare(self, rule: Rule, text: str, config: Dict, context: Dict) -> Optional[Dict]:
        """Check numeric comparison (e.g., salary >= minimum_wage)"""
        # Handle special case: calculation from multiple extractions
        if "calculation" in config:
            return self._check_numeric_calculation(rule, text, config, context)
        
        # Extract number from text
        extract_pattern = config.get("extract_pattern")
        if not extract_pattern:
            return None
        
        match = re.search(extract_pattern, text, re.IGNORECASE)
        
        if not match:
            return None  # Can't extract number, skip this rule
        
        # Clean and convert to number
        extracted_str = match.group(1).replace(",", "").replace(".", "").replace(" ", "")
        try:
            extracted_value = float(extracted_str)
        except ValueError:
            return None
        
        # Get threshold value
        threshold_param = config.get("threshold_param")
        context_dependent = config.get("context_dependent", False)
        
        if context_dependent:
            # Get value based on context (e.g., region)
            context_key = config.get("context_key")
            context_value = context.get(context_key) if context else None
            
            if not context_value:
                return None  # No context, can't check
            
            threshold_dict = self.parameters.get(threshold_param, {})
            threshold_value = threshold_dict.get(context_value)
        else:
            threshold_value = self.parameters.get(threshold_param)
        
        if threshold_value is None:
            return None  # No threshold configured
        
        # Compare
        operator = config.get("compare_operator", ">=")
        passed = self._compare(extracted_value, operator, threshold_value)
        
        if not passed:
            return self._create_result(rule, False, {
                "extracted_value": int(extracted_value),
                "threshold_value": int(threshold_value),
                "region": context.get(config.get("context_key")) if context else None
            })
        
        return None
    
    def _check_numeric_calculation(self, rule: Rule, text: str, config: Dict, context: Dict) -> Optional[Dict]:
        """Check numeric comparison with calculation (e.g., hours_per_day * days_per_week)"""
        extract_patterns = config.get("extract_patterns", [])
        
        # Try to extract values
        values = {}
        
        # Pattern 1: Extract hours/day and days/week
        if len(extract_patterns) > 0:
            pattern1 = extract_patterns[0]
            match = re.search(pattern1, text, re.IGNORECASE)
            if match:
                try:
                    values["hours_per_day"] = float(match.group(1))
                    values["days_per_week"] = float(match.group(2))
                except (ValueError, IndexError):
                    pass
        
        # Pattern 2: Direct hours/week
        if len(extract_patterns) > 1 and not values:
            pattern2 = extract_patterns[1]
            match = re.search(pattern2, text, re.IGNORECASE)
            if match:
                try:
                    values["total_hours"] = float(match.group(1))
                except (ValueError, IndexError):
                    pass
        
        if not values:
            return None  # Can't extract values
        
        # Calculate
        calculation = config.get("calculation")
        if "hours_per_day" in values and "days_per_week" in values:
            calculated_hours = values["hours_per_day"] * values["days_per_week"]
        elif "total_hours" in values:
            calculated_hours = values["total_hours"]
        else:
            return None
        
        # Get threshold
        threshold_param = config.get("threshold_param")
        threshold_value = self.parameters.get(threshold_param)
        
        if threshold_value is None:
            return None
        
        # Compare
        operator = config.get("compare_operator", "<=")
        passed = self._compare(calculated_hours, operator, threshold_value)
        
        if not passed:
            return self._create_result(rule, False, {
                "calculated_hours": int(calculated_hours),
                "threshold_value": int(threshold_value),
                **values
            })
        
        return None
    
    def _check_keywords(self, rule: Rule, text: str, config: Dict) -> Optional[Dict]:
        """Check if required keywords are present"""
        required_keywords = config.get("required_keywords", [])
        optional_keywords = config.get("optional_keywords", [])
        min_optional = config.get("min_optional_count", 0)
        
        text_lower = text.lower()
        
        # Check required
        missing_required = []
        for keyword in required_keywords:
            if keyword.lower() not in text_lower:
                missing_required.append(keyword)
        
        # Check optional
        found_optional = 0
        for keyword in optional_keywords:
            if keyword.lower() in text_lower:
                found_optional += 1
        
        passed = (len(missing_required) == 0) and (found_optional >= min_optional)
        
        if not passed:
            return self._create_result(rule, False, {
                "missing_keywords": missing_required,
                "found_optional": found_optional,
                "required_optional": min_optional
            })
        
        return None
    
    def _check_length(self, rule: Rule, text: str, config: Dict) -> Optional[Dict]:
        """Check text length"""
        min_length = config.get("min_length", 0)
        max_length = config.get("max_length", float('inf'))
        
        length = len(text)
        passed = min_length <= length <= max_length
        
        if not passed:
            return self._create_result(rule, False, {
                "actual_length": length,
                "min_length": min_length,
                "max_length": max_length
            })
        
        return None
    
    def _execute_custom_function(self, rule: Rule, text: str, config: Dict, context: Dict) -> Optional[Dict]:
        """Execute custom Python function (ADVANCED - use with caution)"""
        # For security, only allow pre-approved functions
        function_name = config.get("function_name")
        
        # Import from custom_rules module
        try:
            from rules import custom_rules
            func = getattr(custom_rules, function_name)
            result = func(text, context, self.parameters)
            
            if not result.get("passed", True):
                return self._create_result(rule, False, result.get("data", {}))
        except Exception as e:
            print(f"[DynamicRuleEngine] Error executing custom function {function_name}: {e}")
        
        return None
    
    def _compare(self, value1: float, operator: str, value2: float) -> bool:
        """Compare two values with operator"""
        if operator == ">=":
            return value1 >= value2
        elif operator == ">":
            return value1 > value2
        elif operator == "<=":
            return value1 <= value2
        elif operator == "<":
            return value1 < value2
        elif operator == "==":
            return value1 == value2
        elif operator == "!=":
            return value1 != value2
        return False
    
    def _create_result(self, rule: Rule, passed: bool, data: Dict) -> Dict:
        """Create rule check result"""
        # Format message with data
        message = rule.message_template
        recommendation = rule.recommendation_template
        
        for key, value in data.items():
            placeholder = f"{{{key}}}"
            message = message.replace(placeholder, str(value))
            if recommendation:
                recommendation = recommendation.replace(placeholder, str(value))
        
        return {
            "rule_id": rule.rule_id,
            "rule_name": rule.rule_name,
            "passed": passed,
            "severity": rule.severity,
            "category": rule.issue_category,
            "message": message,
            "legal_reference": rule.legal_reference,
            "recommendation": recommendation,
            "data": data
        }
    
    def get_rule_by_id(self, rule_id: str) -> Optional[Rule]:
        """Get a specific rule by ID"""
        return self.db.query(Rule).filter(Rule.rule_id == rule_id).first()
    
    def get_parameter(self, param_name: str) -> Any:
        """Get a parameter value"""
        return self.parameters.get(param_name)
