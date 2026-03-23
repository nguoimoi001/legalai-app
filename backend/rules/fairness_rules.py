"""
Fairness Rules - Detect unfair clauses that disadvantage workers
These clauses may not violate law directly but are heavily biased toward employers
"""

import re
from typing import Optional, Dict, Any
from .base import Rule, RuleResult, RuleType, Severity, IssueCategory


class VagueSalaryRule(Rule):
    """
    Phát hiện điều khoản lương không rõ ràng
    Ví dụ: "theo quyết định công ty", "tùy tình hình"
    """
    
    def __init__(self):
        super().__init__(
            rule_id="FAIR001",
            name="Lương không xác định rõ",
            rule_type=RuleType.VALIDATION,
            severity=Severity.HIGH,
            category=IssueCategory.UNCLEAR,
            description="Phát hiện điều khoản lương mơ hồ, không có con số cụ thể",
            legal_reference="Điều 93 Bộ luật Lao động 2019"
        )
    
    def check(self, clause_text: str, context: Optional[Dict[str, Any]] = None) -> RuleResult:
        """Check for vague salary terms"""
        clause_lower = clause_text.lower()
        
        # Skip if not salary-related
        if not any(kw in clause_lower for kw in ['lương', 'tiền lương', 'thu nhập', 'thù lao']):
            return self.create_result(passed=True, message="Không phải điều khoản lương")
        
        # Red flags for vague salary
        vague_patterns = [
            r'theo\s+quyết\s+định\s+(của\s+)?công\s+ty',
            r'tùy\s+(theo\s+)?tình\s+hình',
            r'có\s+thể\s+có\s+hoặc\s+không',
            r'do\s+công\s+ty\s+quyết\s+định',
            r'không\s+cố\s+định',
            r'thay\s+đổi\s+tùy\s+theo',
            r'sẽ\s+được\s+thông\s+báo\s+sau',
        ]
        
        found_issues = []
        for pattern in vague_patterns:
            if re.search(pattern, clause_lower):
                found_issues.append(pattern)
        
        # Check if there's a specific salary amount
        has_specific_amount = bool(re.search(r'\d+[.,]?\d*\s*(triệu|nghìn|đồng|vnd)', clause_lower))
        
        if found_issues and not has_specific_amount:
            return self.create_result(
                passed=False,
                message="Điều khoản lương không xác định rõ mức lương cụ thể",
                recommendation="Yêu cầu ghi rõ mức lương cụ thể (số tiền) trong hợp đồng. "
                              "Tránh các cụm từ mơ hồ như 'theo quyết định công ty', 'tùy tình hình'.",
                details={
                    'vague_phrases': found_issues,
                    'has_amount': has_specific_amount
                }
            )
        
        return self.create_result(
            passed=True,
            message="Điều khoản lương có mức cụ thể"
        )


class UnilateralChangeRule(Rule):
    """
    Phát hiện điều khoản cho phép công ty thay đổi đơn phương
    Ví dụ: "Công ty có quyền thay đổi...", "Công ty quyết định..."
    """
    
    def __init__(self):
        super().__init__(
            rule_id="FAIR002",
            name="Quyền thay đổi đơn phương",
            rule_type=RuleType.VALIDATION,
            severity=Severity.MEDIUM,
            category=IssueCategory.UNCLEAR,
            description="Phát hiện điều khoản cho phép công ty thay đổi điều kiện đơn phương",
            legal_reference="Điều 34, 35 Bộ luật Lao động 2019"
        )
    
    def check(self, clause_text: str, context: Optional[Dict[str, Any]] = None) -> RuleResult:
        """Check for unilateral change clauses"""
        clause_lower = clause_text.lower()
        
        # Patterns indicating unilateral power
        unilateral_patterns = [
            r'công\s+ty\s+có\s+quyền\s+(thay\s+đổi|điều\s+chỉnh)',
            r'công\s+ty\s+quyết\s+định',
            r'do\s+công\s+ty\s+(quy\s+định|quyết\s+định)',
            r'tùy\s+theo\s+quyết\s+định\s+của\s+công\s+ty',
            r'công\s+ty\s+có\s+thể\s+thay\s+đổi',
        ]
        
        # Check for mutual agreement phrases (good)
        has_mutual_agreement = any(phrase in clause_lower for phrase in [
            'thỏa thuận',
            'hai bên',
            'đồng ý',
            'bằng văn bản',
        ])
        
        found_unilateral = []
        for pattern in unilateral_patterns:
            if re.search(pattern, clause_lower):
                found_unilateral.append(pattern)
        
        if found_unilateral and not has_mutual_agreement:
            return self.create_result(
                passed=False,
                message="Điều khoản cho phép công ty thay đổi điều kiện đơn phương",
                recommendation="Bổ sung yêu cầu thỏa thuận bằng văn bản giữa hai bên khi có thay đổi. "
                              "Tránh để công ty có quyền thay đổi tùy ý.",
                details={
                    'unilateral_phrases': found_unilateral,
                    'has_mutual_agreement': has_mutual_agreement
                }
            )
        
        return self.create_result(
            passed=True,
            message="Điều khoản có yêu cầu thỏa thuận hai bên"
        )


class VaguePaymentTermsRule(Rule):
    """
    Phát hiện thời hạn trả lương không rõ ràng
    Ví dụ: "tùy tình hình tài chính", "không cố định"
    """
    
    def __init__(self):
        super().__init__(
            rule_id="FAIR003",
            name="Thời hạn trả lương không rõ",
            rule_type=RuleType.VALIDATION,
            severity=Severity.HIGH,
            category=IssueCategory.UNCLEAR,
            description="Phát hiện thời hạn trả lương mơ hồ hoặc không cố định",
            legal_reference="Điều 97 Bộ luật Lao động 2019"
        )
    
    def check(self, clause_text: str, context: Optional[Dict[str, Any]] = None) -> RuleResult:
        """Check for vague payment terms"""
        clause_lower = clause_text.lower()
        
        # Skip if not payment-related
        if not any(kw in clause_lower for kw in ['trả lương', 'thanh toán', 'chi trả']):
            return self.create_result(passed=True, message="Không phải điều khoản trả lương")
        
        # Red flags for vague payment timing
        vague_payment_patterns = [
            r'tùy\s+(theo\s+)?tình\s+hình\s+tài\s+chính',
            r'không\s+cố\s+định',
            r'khi\s+có\s+điều\s+kiện',
            r'tùy\s+khả\s+năng',
            r'theo\s+quyết\s+định\s+của\s+công\s+ty',
        ]
        
        # Check for specific payment date
        has_specific_date = bool(re.search(r'(ngày|cuối|đầu|giữa)\s+\d+|hàng\s+tháng', clause_lower))
        
        found_vague = []
        for pattern in vague_payment_patterns:
            if re.search(pattern, clause_lower):
                found_vague.append(pattern)
        
        if found_vague:
            return self.create_result(
                passed=False,
                message="Thời hạn trả lương không rõ ràng hoặc phụ thuộc vào tình hình công ty",
                recommendation="Yêu cầu ghi rõ ngày trả lương cụ thể (ví dụ: ngày 5 hàng tháng). "
                              "Theo luật, lương phải được trả đúng hạn, không phụ thuộc tình hình tài chính.",
                details={
                    'vague_phrases': found_vague,
                    'has_specific_date': has_specific_date
                }
            )
        
        return self.create_result(
            passed=True,
            message="Thời hạn trả lương được quy định rõ ràng"
        )


class ExcessivePenaltyRule(Rule):
    """
    Phát hiện điều khoản phạt quá mức
    Ví dụ: "hoàn trả 200% chi phí", "phạt 5 lần lương"
    """
    
    def __init__(self):
        super().__init__(
            rule_id="FAIR004",
            name="Điều khoản phạt quá mức",
            rule_type=RuleType.CALCULATION,
            severity=Severity.HIGH,
            category=IssueCategory.LEGAL_VIOLATION,
            description="Phát hiện điều khoản phạt hoặc bồi thường quá mức",
            legal_reference="Điều 59, 60 Bộ luật Lao động 2019"
        )
    
    def check(self, clause_text: str, context: Optional[Dict[str, Any]] = None) -> RuleResult:
        """Check for excessive penalties"""
        clause_lower = clause_text.lower()
        
        # Skip if not penalty-related
        if not any(kw in clause_lower for kw in ['phạt', 'bồi thường', 'hoàn trả', 'bồi hoàn']):
            return self.create_result(passed=True, message="Không phải điều khoản phạt")
        
        # Extract penalty percentages/multiples
        penalty_patterns = [
            r'(\d+)\s*%\s*(chi\s+phí|lương)',
            r'(\d+)\s*lần\s*(chi\s+phí|lương)',
            r'hoàn\s+trả\s+(\d+)\s*%',
        ]
        
        excessive_penalties = []
        for pattern in penalty_patterns:
            matches = re.finditer(pattern, clause_lower)
            for match in matches:
                amount = int(match.group(1))
                if amount > 100:  # More than 100% is excessive
                    excessive_penalties.append(f"{amount}% hoặc {amount} lần")
        
        if excessive_penalties:
            return self.create_result(
                passed=False,
                message=f"Điều khoản phạt quá mức: {', '.join(excessive_penalties)}",
                recommendation="Theo Điều 60 BLLĐ 2019, người lao động chỉ phải bồi thường chi phí đào tạo "
                              "theo tỷ lệ thời gian thực tế làm việc. Mức phạt không được vượt quá 100% chi phí.",
                details={
                    'excessive_amounts': excessive_penalties
                }
            )
        
        return self.create_result(
            passed=True,
            message="Mức phạt/bồi thường hợp lý"
        )
