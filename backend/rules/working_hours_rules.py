"""
Rules for working hours validation
Based on Vietnamese Labor Code 2019
"""

import re
from typing import Optional, Dict, Any
from .base import Rule, RuleResult, RuleType, Severity, IssueCategory


class MaxWorkingHoursRule(Rule):
    """
    Kiểm tra giờ làm việc không vượt quá 48h/tuần
    Điều 106 Bộ luật Lao động 2019
    """
    
    def __init__(self):
        super().__init__(
            rule_id="WH001",
            name="Giờ làm việc tối đa",
            rule_type=RuleType.CALCULATION,
            severity=Severity.HIGH,
            category=IssueCategory.LEGAL_VIOLATION,
            description="Kiểm tra giờ làm việc không vượt quá 48 giờ/tuần",
            legal_reference="Điều 106 Bộ luật Lao động 2019"
        )
    
    def check(self, clause_text: str, context: Optional[Dict[str, Any]] = None) -> RuleResult:
        """Check working hours"""
        clause_lower = clause_text.lower()
        
        # Extract hours per day
        hours_per_day = self._extract_hours_per_day(clause_text)
        days_per_week = self._extract_days_per_week(clause_text)
        hours_per_week = self._extract_hours_per_week(clause_text)
        
        # Calculate total hours
        calculated_hours = None
        if hours_per_day and days_per_week:
            calculated_hours = hours_per_day * days_per_week
        elif hours_per_week:
            calculated_hours = hours_per_week
        
        if calculated_hours is None:
            # Cannot determine hours
            return self.create_result(
                passed=True,
                message="Không xác định được tổng giờ làm việc từ điều khoản",
                confidence=0.5
            )
        
        if calculated_hours > 48:
            return self.create_result(
                passed=False,
                message=f"Giờ làm việc {calculated_hours}h/tuần vượt quá giới hạn 48h/tuần",
                recommendation="Giảm giờ làm việc xuống tối đa 48h/tuần hoặc 8h/ngày theo quy định",
                details={
                    'hours_per_day': hours_per_day,
                    'days_per_week': days_per_week,
                    'total_hours': calculated_hours,
                    'max_allowed': 48
                }
            )
        
        return self.create_result(
            passed=True,
            message=f"Giờ làm việc {calculated_hours}h/tuần phù hợp với quy định",
            details={
                'hours_per_day': hours_per_day,
                'days_per_week': days_per_week,
                'total_hours': calculated_hours
            }
        )
    
    def _extract_hours_per_day(self, text: str) -> Optional[float]:
        """Extract hours per day from text"""
        patterns = [
            r'(\d+(?:\.\d+)?)\s*giờ\s*/\s*ngày',
            r'(\d+(?:\.\d+)?)\s*giờ\s*mỗi\s*ngày',
            r'(\d+(?:\.\d+)?)\s*giờ\s*làm\s*việc\s*mỗi\s*ngày',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                return float(match.group(1))
        return None
    
    def _extract_days_per_week(self, text: str) -> Optional[int]:
        """Extract days per week from text"""
        patterns = [
            r'(\d+)\s*ngày\s*/\s*tuần',
            r'(\d+)\s*ngày\s*mỗi\s*tuần',
            r'(\d+)\s*ngày\s*làm\s*việc\s*trong\s*tuần',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                return int(match.group(1))
        return None
    
    def _extract_hours_per_week(self, text: str) -> Optional[float]:
        """Extract hours per week from text"""
        patterns = [
            r'(\d+(?:\.\d+)?)\s*giờ\s*/\s*tuần',
            r'(\d+(?:\.\d+)?)\s*giờ\s*mỗi\s*tuần',
            r'(\d+(?:\.\d+)?)\s*giờ\s*làm\s*việc\s*trong\s*tuần',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                return float(match.group(1))
        return None


class NormalWorkingHoursRule(Rule):
    """
    Kiểm tra giờ làm việc bình thường không quá 8h/ngày
    Điều 106 Bộ luật Lao động 2019
    """
    
    def __init__(self):
        super().__init__(
            rule_id="WH002",
            name="Giờ làm việc bình thường",
            rule_type=RuleType.VALIDATION,
            severity=Severity.MEDIUM,
            category=IssueCategory.LEGAL_VIOLATION,
            description="Giờ làm việc bình thường không quá 8 giờ/ngày",
            legal_reference="Điều 106 Bộ luật Lao động 2019"
        )
    
    def check(self, clause_text: str, context: Optional[Dict[str, Any]] = None) -> RuleResult:
        """Check normal working hours"""
        hours_per_day = self._extract_hours_per_day(clause_text)
        
        if hours_per_day is None:
            return self.create_result(
                passed=True,
                message="Không xác định được giờ làm việc mỗi ngày",
                confidence=0.5
            )
        
        if hours_per_day > 8:
            return self.create_result(
                passed=False,
                message=f"Giờ làm việc {hours_per_day}h/ngày vượt quá giới hạn bình thường 8h/ngày",
                recommendation="Giảm xuống 8h/ngày hoặc quy định rõ về làm thêm giờ",
                details={
                    'hours_per_day': hours_per_day,
                    'max_normal': 8
                }
            )
        
        return self.create_result(
            passed=True,
            message=f"Giờ làm việc {hours_per_day}h/ngày phù hợp",
            details={'hours_per_day': hours_per_day}
        )
    
    def _extract_hours_per_day(self, text: str) -> Optional[float]:
        """Extract hours per day from text"""
        patterns = [
            r'(\d+(?:\.\d+)?)\s*giờ\s*/\s*ngày',
            r'(\d+(?:\.\d+)?)\s*giờ\s*mỗi\s*ngày',
            r'(\d+(?:\.\d+)?)\s*giờ\s*làm\s*việc\s*mỗi\s*ngày',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                return float(match.group(1))
        return None


class OvertimeRule(Rule):
    """
    Kiểm tra quy định về làm thêm giờ
    Điều 107 Bộ luật Lao động 2019
    """
    
    def __init__(self):
        super().__init__(
            rule_id="WH003",
            name="Quy định làm thêm giờ",
            rule_type=RuleType.MANDATORY,
            severity=Severity.LOW,
            category=IssueCategory.MISSING_INFO,
            description="Hợp đồng nên có quy định về làm thêm giờ",
            legal_reference="Điều 107 Bộ luật Lao động 2019"
        )
    
    def check(self, clause_text: str, context: Optional[Dict[str, Any]] = None) -> RuleResult:
        """Check overtime provisions"""
        clause_lower = clause_text.lower()
        
        overtime_keywords = [
            'làm thêm giờ',
            'tăng ca',
            'overtime',
            'ngoài giờ',
            'làm ngoài giờ'
        ]
        
        has_overtime = any(keyword in clause_lower for keyword in overtime_keywords)
        
        if not has_overtime:
            return self.create_result(
                passed=False,
                message="Hợp đồng chưa có quy định về làm thêm giờ",
                recommendation="Bổ sung điều khoản về làm thêm giờ: điều kiện, mức lương, giới hạn",
                details={'missing': 'overtime_clause'}
            )
        
        return self.create_result(
            passed=True,
            message="Hợp đồng có đề cập đến làm thêm giờ",
            details={'has_overtime': True}
        )
