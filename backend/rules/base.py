"""
Base classes for Rule Engine
"""

from enum import Enum
from dataclasses import dataclass
from typing import Optional, Callable, List, Dict, Any
from abc import ABC, abstractmethod


class RuleType(str, Enum):
    """Type of rule check"""
    MANDATORY = "mandatory"          # Kiểm tra trường bắt buộc
    VALIDATION = "validation"        # Validate dữ liệu
    CALCULATION = "calculation"      # Kiểm tra tính toán
    LOGIC = "logic"                  # Kiểm tra logic
    INDUSTRY = "industry"            # Đặc thù ngành


class Severity(str, Enum):
    """Severity level of issue"""
    CRITICAL = "critical"    # Vi phạm nghiêm trọng (90-100)
    HIGH = "high"           # Rủi ro cao (70-89)
    MEDIUM = "medium"       # Rủi ro trung bình (40-69)
    LOW = "low"            # Rủi ro thấp (20-39)
    INFO = "info"          # Thông tin tham khảo (0-19)


class IssueCategory(str, Enum):
    """Category of issue found"""
    LEGAL_VIOLATION = "legal_violation"      # Vi phạm pháp luật
    MISSING_INFO = "missing_info"            # Thiếu thông tin
    UNCLEAR = "unclear"                      # Không rõ ràng
    CALCULATION_ERROR = "calculation_error"  # Sai tính toán
    LOGIC_ERROR = "logic_error"             # Sai logic
    SUGGESTION = "suggestion"                # Gợi ý cải thiện


@dataclass
class RuleResult:
    """Result from a rule check"""
    rule_id: str
    rule_name: str
    passed: bool
    severity: Severity
    category: IssueCategory
    message: str
    legal_reference: Optional[str] = None
    recommendation: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
    confidence: float = 1.0  # 0-1, độ tin cậy của rule
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'rule_id': self.rule_id,
            'rule_name': self.rule_name,
            'passed': self.passed,
            'severity': self.severity.value,
            'category': self.category.value,
            'message': self.message,
            'legal_reference': self.legal_reference,
            'recommendation': self.recommendation,
            'details': self.details,
            'confidence': self.confidence
        }


class Rule(ABC):
    """Base class for all rules"""
    
    def __init__(
        self,
        rule_id: str,
        name: str,
        rule_type: RuleType,
        severity: Severity,
        category: IssueCategory,
        description: str = "",
        legal_reference: Optional[str] = None
    ):
        self.rule_id = rule_id
        self.name = name
        self.rule_type = rule_type
        self.severity = severity
        self.category = category
        self.description = description
        self.legal_reference = legal_reference
    
    @abstractmethod
    def check(self, clause_text: str, context: Optional[Dict[str, Any]] = None) -> RuleResult:
        """
        Check if the clause passes this rule
        
        Args:
            clause_text: Text of the clause to check
            context: Additional context (contract type, industry, etc.)
            
        Returns:
            RuleResult with check outcome
        """
        pass
    
    def create_result(
        self,
        passed: bool,
        message: str,
        recommendation: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        confidence: float = 1.0
    ) -> RuleResult:
        """Helper to create RuleResult"""
        return RuleResult(
            rule_id=self.rule_id,
            rule_name=self.name,
            passed=passed,
            severity=self.severity,
            category=self.category,
            message=message,
            legal_reference=self.legal_reference,
            recommendation=recommendation,
            details=details,
            confidence=confidence
        )
