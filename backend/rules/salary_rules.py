"""
Rules for salary validation
Based on Vietnamese Labor Code 2019
"""

import re
from typing import Optional, Dict, Any
from .base import Rule, RuleResult, RuleType, Severity, IssueCategory


class MinimumWageRule(Rule):
    """
    Kiểm tra lương tối thiểu
    Nghị định 38/2022/NĐ-CP
    """
    
    # Lương tối thiểu vùng (VNĐ/tháng) - cập nhật 2024
    MINIMUM_WAGES = {
        'vung_1': 4_680_000,  # Vùng I
        'vung_2': 4_160_000,  # Vùng II
        'vung_3': 3_640_000,  # Vùng III
        'vung_4': 3_250_000,  # Vùng IV
    }
    
    def __init__(self):
        super().__init__(
            rule_id="SAL001",
            name="Lương tối thiểu",
            rule_type=RuleType.VALIDATION,
            severity=Severity.CRITICAL,
            category=IssueCategory.LEGAL_VIOLATION,
            description="Lương không được thấp hơn mức tối thiểu vùng",
            legal_reference="Nghị định 38/2022/NĐ-CP"
        )
    
    def check(self, clause_text: str, context: Optional[Dict[str, Any]] = None) -> RuleResult:
        """Check minimum wage"""
        salary = self._extract_salary(clause_text)
        
        if salary is None:
            return self.create_result(
                passed=True,
                message="Không xác định được mức lương từ điều khoản",
                confidence=0.5
            )
        
        # Determine region from context or use lowest minimum wage
        region = context.get('region', 'vung_4') if context else 'vung_4'
        min_wage = self.MINIMUM_WAGES.get(region, self.MINIMUM_WAGES['vung_4'])
        
        if salary < min_wage:
            return self.create_result(
                passed=False,
                message=f"Lương {salary:,.0f} VNĐ thấp hơn mức tối thiểu {min_wage:,.0f} VNĐ",
                recommendation=f"Tăng lương lên ít nhất {min_wage:,.0f} VNĐ theo quy định vùng {region.upper()}",
                details={
                    'salary': salary,
                    'minimum_wage': min_wage,
                    'region': region,
                    'difference': min_wage - salary
                }
            )
        
        return self.create_result(
            passed=True,
            message=f"Lương {salary:,.0f} VNĐ đạt mức tối thiểu",
            details={
                'salary': salary,
                'minimum_wage': min_wage,
                'region': region
            }
        )
    
    def _extract_salary(self, text: str) -> Optional[float]:
        """Extract salary amount from text"""
        # Patterns for salary
        patterns = [
            r'(\d+(?:[.,]\d+)*)\s*(?:triệu|tr)',  # X triệu
            r'(\d+(?:[.,]\d+)*)\s*(?:vnđ|vnd|đồng)',  # X VNĐ
            r'lương\s*(?:cơ\s*bản\s*)?(?:là\s*)?(\d+(?:[.,]\d+)*)',  # lương X
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                amount_str = match.group(1).replace(',', '').replace('.', '')
                amount = float(amount_str)
                
                # Convert triệu to VNĐ
                if 'triệu' in text.lower() or 'tr' in text.lower():
                    amount = amount * 1_000_000
                
                return amount
        
        return None


class SalaryPaymentTermsRule(Rule):
    """
    Kiểm tra quy định về thanh toán lương
    Điều 96 Bộ luật Lao động 2019
    """
    
    def __init__(self):
        super().__init__(
            rule_id="SAL002",
            name="Kỳ thanh toán lương",
            rule_type=RuleType.MANDATORY,
            severity=Severity.MEDIUM,
            category=IssueCategory.MISSING_INFO,
            description="Hợp đồng phải quy định rõ kỳ thanh toán lương",
            legal_reference="Điều 96 Bộ luật Lao động 2019"
        )
    
    def check(self, clause_text: str, context: Optional[Dict[str, Any]] = None) -> RuleResult:
        """Check salary payment terms"""
        clause_lower = clause_text.lower()
        
        payment_keywords = [
            'thanh toán',
            'trả lương',
            'chi trả',
            'hàng tháng',
            'mỗi tháng',
            'cuối tháng',
            'đầu tháng',
            'ngày'
        ]
        
        has_payment_terms = any(keyword in clause_lower for keyword in payment_keywords)
        
        if not has_payment_terms:
            return self.create_result(
                passed=False,
                message="Chưa quy định rõ kỳ thanh toán lương",
                recommendation="Bổ sung thời điểm thanh toán lương cụ thể (ví dụ: ngày 5 hàng tháng)",
                details={'missing': 'payment_terms'}
            )
        
        return self.create_result(
            passed=True,
            message="Có quy định về kỳ thanh toán lương",
            details={'has_payment_terms': True}
        )


class SalaryComponentsRule(Rule):
    """
    Kiểm tra các thành phần lương
    Điều 90 Bộ luật Lao động 2019
    """
    
    def __init__(self):
        super().__init__(
            rule_id="SAL003",
            name="Cấu thành lương",
            rule_type=RuleType.MANDATORY,
            severity=Severity.LOW,
            category=IssueCategory.MISSING_INFO,
            description="Nên quy định rõ các thành phần lương",
            legal_reference="Điều 90 Bộ luật Lao động 2019"
        )
    
    def check(self, clause_text: str, context: Optional[Dict[str, Any]] = None) -> RuleResult:
        """Check salary components"""
        clause_lower = clause_text.lower()
        
        components = {
            'luong_co_ban': ['lương cơ bản', 'lương chính'],
            'phu_cap': ['phụ cấp', 'trợ cấp'],
            'thuong': ['thưởng', 'bonus'],
            'bao_hiem': ['bảo hiểm', 'bhxh', 'bhyt', 'bhtn']
        }
        
        found_components = []
        for comp_name, keywords in components.items():
            if any(keyword in clause_lower for keyword in keywords):
                found_components.append(comp_name)
        
        if len(found_components) < 2:
            return self.create_result(
                passed=False,
                message="Chưa quy định đầy đủ các thành phần lương",
                recommendation="Nên quy định rõ: lương cơ bản, phụ cấp, thưởng, bảo hiểm",
                details={
                    'found_components': found_components,
                    'missing_components': [k for k in components.keys() if k not in found_components]
                }
            )
        
        return self.create_result(
            passed=True,
            message=f"Có quy định về {len(found_components)} thành phần lương",
            details={'components': found_components}
        )
