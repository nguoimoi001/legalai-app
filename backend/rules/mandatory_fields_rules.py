"""
Rules for mandatory contract fields
Based on Vietnamese Labor Code 2019
"""

import re
from typing import Optional, Dict, Any, List
from .base import Rule, RuleResult, RuleType, Severity, IssueCategory


class ContractPartyNamesRule(Rule):
    """
    Kiểm tra tên các bên trong hợp đồng
    Điều 16 Bộ luật Lao động 2019
    """
    
    def __init__(self):
        super().__init__(
            rule_id="MF001",
            name="Tên các bên hợp đồng",
            rule_type=RuleType.MANDATORY,
            severity=Severity.HIGH,
            category=IssueCategory.MISSING_INFO,
            description="Hợp đồng phải có tên đầy đủ của người lao động và người sử dụng lao động",
            legal_reference="Điều 16 Bộ luật Lao động 2019"
        )
    
    def check(self, clause_text: str, context: Optional[Dict[str, Any]] = None) -> RuleResult:
        """Check party names"""
        clause_lower = clause_text.lower()
        
        # Check for employee name
        employee_keywords = [
            'người lao động',
            'bên b',
            'ông/bà',
            'họ và tên'
        ]
        
        # Check for employer name
        employer_keywords = [
            'công ty',
            'doanh nghiệp',
            'người sử dụng lao động',
            'bên a'
        ]
        
        has_employee = any(keyword in clause_lower for keyword in employee_keywords)
        has_employer = any(keyword in clause_lower for keyword in employer_keywords)
        
        missing = []
        if not has_employee:
            missing.append('tên người lao động')
        if not has_employer:
            missing.append('tên người sử dụng lao động')
        
        if missing:
            return self.create_result(
                passed=False,
                message=f"Thiếu thông tin: {', '.join(missing)}",
                recommendation="Bổ sung đầy đủ họ tên, địa chỉ của cả hai bên",
                details={'missing_fields': missing}
            )
        
        return self.create_result(
            passed=True,
            message="Có đầy đủ thông tin các bên hợp đồng",
            details={'has_employee': has_employee, 'has_employer': has_employer}
        )


class JobDescriptionRule(Rule):
    """
    Kiểm tra mô tả công việc
    Điều 16 Bộ luật Lao động 2019
    """
    
    def __init__(self):
        super().__init__(
            rule_id="MF002",
            name="Mô tả công việc",
            rule_type=RuleType.MANDATORY,
            severity=Severity.MEDIUM,
            category=IssueCategory.MISSING_INFO,
            description="Hợp đồng phải có mô tả công việc cụ thể",
            legal_reference="Điều 16 Bộ luật Lao động 2019"
        )
    
    def check(self, clause_text: str, context: Optional[Dict[str, Any]] = None) -> RuleResult:
        """Check job description"""
        clause_lower = clause_text.lower()
        
        job_keywords = [
            'công việc',
            'nhiệm vụ',
            'chức danh',
            'vị trí',
            'trách nhiệm',
            'phạm vi công việc'
        ]
        
        has_job_desc = any(keyword in clause_lower for keyword in job_keywords)
        
        if not has_job_desc:
            return self.create_result(
                passed=False,
                message="Chưa có mô tả công việc cụ thể",
                recommendation="Bổ sung mô tả chi tiết về công việc, nhiệm vụ, trách nhiệm",
                details={'missing': 'job_description'}
            )
        
        # Check if description is detailed enough (at least 20 words)
        words = clause_text.split()
        if len(words) < 20:
            return self.create_result(
                passed=False,
                message="Mô tả công việc quá ngắn gọn",
                recommendation="Mô tả chi tiết hơn về công việc, nhiệm vụ cụ thể",
                details={'word_count': len(words), 'min_required': 20}
            )
        
        return self.create_result(
            passed=True,
            message="Có mô tả công việc đầy đủ",
            details={'has_job_desc': True, 'word_count': len(words)}
        )


class WorkLocationRule(Rule):
    """
    Kiểm tra địa điểm làm việc
    Điều 16 Bộ luật Lao động 2019
    """
    
    def __init__(self):
        super().__init__(
            rule_id="MF003",
            name="Địa điểm làm việc",
            rule_type=RuleType.MANDATORY,
            severity=Severity.MEDIUM,
            category=IssueCategory.MISSING_INFO,
            description="Hợp đồng phải quy định địa điểm làm việc",
            legal_reference="Điều 16 Bộ luật Lao động 2019"
        )
    
    def check(self, clause_text: str, context: Optional[Dict[str, Any]] = None) -> RuleResult:
        """Check work location"""
        clause_lower = clause_text.lower()
        
        location_keywords = [
            'địa điểm làm việc',
            'nơi làm việc',
            'văn phòng',
            'trụ sở',
            'địa chỉ làm việc',
            'tại'
        ]
        
        has_location = any(keyword in clause_lower for keyword in location_keywords)
        
        if not has_location:
            return self.create_result(
                passed=False,
                message="Chưa quy định địa điểm làm việc",
                recommendation="Bổ sung địa chỉ cụ thể nơi làm việc",
                details={'missing': 'work_location'}
            )
        
        return self.create_result(
            passed=True,
            message="Có quy định địa điểm làm việc",
            details={'has_location': True}
        )


class ContractTermRule(Rule):
    """
    Kiểm tra thời hạn hợp đồng
    Điều 16, 20 Bộ luật Lao động 2019
    """
    
    def __init__(self):
        super().__init__(
            rule_id="MF004",
            name="Thời hạn hợp đồng",
            rule_type=RuleType.MANDATORY,
            severity=Severity.HIGH,
            category=IssueCategory.MISSING_INFO,
            description="Hợp đồng phải quy định rõ thời hạn",
            legal_reference="Điều 16, 20 Bộ luật Lao động 2019"
        )
    
    def check(self, clause_text: str, context: Optional[Dict[str, Any]] = None) -> RuleResult:
        """Check contract term"""
        clause_lower = clause_text.lower()
        
        # Check for contract type
        indefinite_keywords = ['không xác định thời hạn', 'vô thời hạn']
        definite_keywords = ['xác định thời hạn', 'có thời hạn', 'tháng', 'năm']
        seasonal_keywords = ['theo mùa vụ', 'công việc nhất định']
        
        has_indefinite = any(keyword in clause_lower for keyword in indefinite_keywords)
        has_definite = any(keyword in clause_lower for keyword in definite_keywords)
        has_seasonal = any(keyword in clause_lower for keyword in seasonal_keywords)
        
        if not (has_indefinite or has_definite or has_seasonal):
            return self.create_result(
                passed=False,
                message="Chưa quy định loại và thời hạn hợp đồng",
                recommendation="Quy định rõ: hợp đồng xác định thời hạn, không xác định thời hạn, hoặc theo mùa vụ",
                details={'missing': 'contract_term'}
            )
        
        # Check for start date
        date_keywords = ['ngày', 'bắt đầu', 'có hiệu lực', 'kể từ']
        has_date = any(keyword in clause_lower for keyword in date_keywords)
        
        if not has_date:
            return self.create_result(
                passed=False,
                message="Chưa quy định ngày bắt đầu hợp đồng",
                recommendation="Bổ sung ngày bắt đầu có hiệu lực của hợp đồng",
                details={'missing': 'start_date'}
            )
        
        return self.create_result(
            passed=True,
            message="Có quy định đầy đủ về thời hạn hợp đồng",
            details={
                'has_term': True,
                'indefinite': has_indefinite,
                'definite': has_definite,
                'seasonal': has_seasonal
            }
        )


class ProbationPeriodRule(Rule):
    """
    Kiểm tra thời gian thử việc
    Điều 24 Bộ luật Lao động 2019
    """
    
    def __init__(self):
        super().__init__(
            rule_id="MF005",
            name="Thời gian thử việc",
            rule_type=RuleType.VALIDATION,
            severity=Severity.MEDIUM,
            category=IssueCategory.LEGAL_VIOLATION,
            description="Thời gian thử việc không được vượt quá quy định",
            legal_reference="Điều 24 Bộ luật Lao động 2019"
        )
    
    def check(self, clause_text: str, context: Optional[Dict[str, Any]] = None) -> RuleResult:
        """Check probation period"""
        clause_lower = clause_text.lower()
        
        # Check if has probation
        probation_keywords = ['thử việc', 'thời gian thử việc']
        has_probation = any(keyword in clause_lower for keyword in probation_keywords)
        
        if not has_probation:
            return self.create_result(
                passed=True,
                message="Không có thời gian thử việc",
                confidence=0.8
            )
        
        # Extract probation duration
        duration = self._extract_probation_duration(clause_text)
        
        if duration is None:
            return self.create_result(
                passed=True,
                message="Không xác định được thời gian thử việc cụ thể",
                confidence=0.5
            )
        
        # Check limits based on job level
        # Quản lý: 180 ngày, Chuyên môn cao: 60 ngày, Khác: 30 ngày
        max_days = 180  # Assume highest level if not specified
        
        if duration > max_days:
            return self.create_result(
                passed=False,
                message=f"Thời gian thử việc {duration} ngày vượt quá giới hạn {max_days} ngày",
                recommendation="Giảm thời gian thử việc theo quy định: Quản lý ≤180 ngày, Chuyên môn cao ≤60 ngày, Khác ≤30 ngày",
                details={
                    'probation_days': duration,
                    'max_allowed': max_days
                }
            )
        
        return self.create_result(
            passed=True,
            message=f"Thời gian thử việc {duration} ngày phù hợp",
            details={'probation_days': duration}
        )
    
    def _extract_probation_duration(self, text: str) -> Optional[int]:
        """Extract probation duration in days"""
        # Pattern for months
        month_pattern = r'(\d+)\s*tháng'
        match = re.search(month_pattern, text.lower())
        if match:
            return int(match.group(1)) * 30
        
        # Pattern for days
        day_pattern = r'(\d+)\s*ngày'
        match = re.search(day_pattern, text.lower())
        if match:
            return int(match.group(1))
        
        return None
