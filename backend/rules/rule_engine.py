"""
Main Rule Engine
Orchestrates all rule checks
"""

from typing import List, Dict, Any, Optional
from .base import Rule, RuleResult, Severity, IssueCategory
from .working_hours_rules import MaxWorkingHoursRule, NormalWorkingHoursRule, OvertimeRule
from .salary_rules import MinimumWageRule, SalaryPaymentTermsRule, SalaryComponentsRule
from .mandatory_fields_rules import (
    ContractPartyNamesRule,
    JobDescriptionRule,
    WorkLocationRule,
    ContractTermRule,
    ProbationPeriodRule
)
from .fairness_rules import (
    VagueSalaryRule,
    UnilateralChangeRule,
    VaguePaymentTermsRule,
    ExcessivePenaltyRule
)


class RuleEngine:
    """
    Main Rule Engine for contract analysis
    Runs all applicable rules and aggregates results
    """
    
    def __init__(self):
        """Initialize with all available rules"""
        self.rules: List[Rule] = []
        self._load_rules()
    
    def _load_rules(self):
        """Load all rule instances"""
        # Working hours rules
        self.rules.append(MaxWorkingHoursRule())
        self.rules.append(NormalWorkingHoursRule())
        self.rules.append(OvertimeRule())
        
        # Salary rules
        self.rules.append(MinimumWageRule())
        self.rules.append(SalaryPaymentTermsRule())
        self.rules.append(SalaryComponentsRule())
        
        # Mandatory fields rules
        self.rules.append(ContractPartyNamesRule())
        self.rules.append(JobDescriptionRule())
        self.rules.append(WorkLocationRule())
        self.rules.append(ContractTermRule())
        self.rules.append(ProbationPeriodRule())
        
        # Fairness rules (NEW - detect unfair clauses)
        self.rules.append(VagueSalaryRule())
        self.rules.append(UnilateralChangeRule())
        self.rules.append(VaguePaymentTermsRule())
        self.rules.append(ExcessivePenaltyRule())
    
    def check_clause(
        self,
        clause_text: str,
        context: Optional[Dict[str, Any]] = None
    ) -> List[RuleResult]:
        """
        Run all applicable rules on a clause
        
        Args:
            clause_text: Text of the clause to check
            context: Additional context (contract type, industry, region, etc.)
            
        Returns:
            List of RuleResult for failed checks only
        """
        results = []
        
        for rule in self.rules:
            try:
                result = rule.check(clause_text, context)
                # Only include FAILED checks (passed=False)
                if not result.passed:
                    results.append(result)
            except Exception as e:
                # Log error but continue with other rules
                print(f"Error in rule {rule.rule_id}: {str(e)}")
                continue
        
        return results
    
    def check_full_contract(
        self,
        contract_text: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Check entire contract text
        
        Args:
            contract_text: Full contract text
            context: Additional context
            
        Returns:
            Dictionary with aggregated results
        """
        # For now, treat entire contract as one clause
        # Later can split into sections
        results = self.check_clause(contract_text, context)
        
        return self._aggregate_results(results)
    
    def _aggregate_results(self, results: List[RuleResult]) -> Dict[str, Any]:
        """
        Aggregate rule results into summary
        
        Returns:
            {
                'total_issues': int,
                'by_severity': {...},
                'by_category': {...},
                'critical_issues': [...],
                'high_issues': [...],
                'medium_issues': [...],
                'low_issues': [...],
                'all_results': [...]
            }
        """
        by_severity = {
            'critical': [],
            'high': [],
            'medium': [],
            'low': [],
            'info': []
        }
        
        by_category = {
            'legal_violation': [],
            'missing_info': [],
            'unclear': [],
            'calculation_error': [],
            'logic_error': [],
            'suggestion': []
        }
        
        for result in results:
            # Group by severity
            by_severity[result.severity.value].append(result.to_dict())
            
            # Group by category
            by_category[result.category.value].append(result.to_dict())
        
        return {
            'total_issues': len(results),
            'by_severity': {
                'critical': len(by_severity['critical']),
                'high': len(by_severity['high']),
                'medium': len(by_severity['medium']),
                'low': len(by_severity['low']),
                'info': len(by_severity['info'])
            },
            'by_category': {
                'legal_violation': len(by_category['legal_violation']),
                'missing_info': len(by_category['missing_info']),
                'unclear': len(by_category['unclear']),
                'calculation_error': len(by_category['calculation_error']),
                'logic_error': len(by_category['logic_error']),
                'suggestion': len(by_category['suggestion'])
            },
            'critical_issues': by_severity['critical'],
            'high_issues': by_severity['high'],
            'medium_issues': by_severity['medium'],
            'low_issues': by_severity['low'],
            'info_items': by_severity['info'],
            'all_results': [r.to_dict() for r in results]
        }
    
    def get_rule_by_id(self, rule_id: str) -> Optional[Rule]:
        """Get a specific rule by ID"""
        for rule in self.rules:
            if rule.rule_id == rule_id:
                return rule
        return None
    
    def get_rules_by_type(self, rule_type: str) -> List[Rule]:
        """Get all rules of a specific type"""
        return [r for r in self.rules if r.rule_type.value == rule_type]
    
    def get_rules_summary(self) -> Dict[str, Any]:
        """Get summary of all loaded rules"""
        return {
            'total_rules': len(self.rules),
            'by_type': {
                'mandatory': len([r for r in self.rules if r.rule_type.value == 'mandatory']),
                'validation': len([r for r in self.rules if r.rule_type.value == 'validation']),
                'calculation': len([r for r in self.rules if r.rule_type.value == 'calculation']),
                'logic': len([r for r in self.rules if r.rule_type.value == 'logic']),
                'industry': len([r for r in self.rules if r.rule_type.value == 'industry'])
            },
            'rules': [
                {
                    'id': r.rule_id,
                    'name': r.name,
                    'type': r.rule_type.value,
                    'severity': r.severity.value,
                    'category': r.category.value,
                    'description': r.description
                }
                for r in self.rules
            ]
        }
