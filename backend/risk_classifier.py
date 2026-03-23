"""
Risk Classifier Service (MODEL 4)
Separate lightweight classifier for category and initial risk assessment.

Architecture:
  2-Step Process:
    Step 1: Fast Classification (this module)
      - Category classification (salary, probation, etc.)
      - Initial risk level estimation (low/medium/high)
      - Uses lightweight model (llama-3.2-3b-preview or similar)
      - Fast: ~500ms per clause
    
    Step 2: Detailed Analysis (LLMGenerator in ai_service_v2.py)
      - Detailed explanation
      - Legal references
      - Recommendations
      - Uses main LLM model
      - Slower but more accurate: ~2-3s per clause

Benefits:
  - Faster: Classification is 4-6x faster than full analysis
  - Cheaper: Smaller model uses less resources
  - Parallel: Can classify all clauses first, then analyze high-risk ones
  - Flexible: Can skip detailed analysis for low-risk clauses
"""

import json
import re
from typing import Dict, List, Optional
from enum import Enum

# Import LLM client from ai_service_v2
from ai_service_v2 import LLMClient, Config


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ClauseCategory(str, Enum):
    SALARY = "salary"
    WORKING_HOURS = "working_hours"
    TERMINATION = "termination"
    PROBATION = "probation"
    DATA_PROTECTION = "data_protection"
    BENEFITS = "benefits"
    OTHER = "other"


class RiskClassifier:
    """
    Lightweight classifier for fast category and risk assessment.
    Uses smaller model (llama-3.2-3b-preview) for speed.
    """
    
    # Category keywords for rule-based fallback
    CATEGORY_KEYWORDS = {
        "salary": ["lương", "tiền lương", "thù lao", "thu nhập", "trả lương", "mức lương"],
        "working_hours": ["giờ làm", "thời giờ", "làm thêm", "ca làm", "giờ nghỉ"],
        "termination": ["chấm dứt", "sa thải", "đơn phương", "nghỉ việc", "thôi việc"],
        "probation": ["thử việc", "thời gian thử việc"],
        "data_protection": ["dữ liệu", "thông tin cá nhân", "bảo mật", "riêng tư"],
        "benefits": ["bảo hiểm", "phúc lợi", "nghỉ phép", "nghỉ lễ", "nghỉ ốm"],
    }
    
    # Risk indicators for rule-based fallback
    HIGH_RISK_KEYWORDS = [
        "vi phạm", "không đúng", "trái", "sai", "thiếu", "dưới", "thấp hơn",
        "không rõ", "mơ hồ", "không có", "bắt buộc", "phạt", "trừ lương"
    ]
    
    SYSTEM_PROMPT = """Bạn là chuyên gia phân loại điều khoản hợp đồng lao động Việt Nam.
Nhiệm vụ: Phân loại nhanh danh mục và đánh giá sơ bộ mức độ rủi ro.
Trả lời CHÍNH XÁC theo format JSON, KHÔNG thêm text ngoài JSON."""
    
    CLASSIFICATION_PROMPT = """Phân loại điều khoản hợp đồng lao động sau:

ĐIỀU KHOẢN:
{clause_text}

DANH MỤC (chọn 1):
- salary: Tiền lương, thù lao, thu nhập
- working_hours: Thời giờ làm việc, làm thêm giờ
- termination: Chấm dứt hợp đồng, sa thải
- probation: Thử việc
- data_protection: Bảo vệ dữ liệu cá nhân
- benefits: Bảo hiểm, phúc lợi, nghỉ phép
- other: Khác

MỨC ĐỘ RỦI RO (đánh giá sơ bộ):
- low: Hợp pháp, rõ ràng, công bằng
- medium: Cần xem xét thêm, có thể gây bất lợi
- high: Vi phạm pháp luật rõ ràng, thiếu thông tin quan trọng

TRẢ LỜI JSON:
{{
    "category": "chọn 1 danh mục",
    "risk_level": "low|medium|high",
    "confidence": 0.0-1.0,
    "reasoning": "1-2 câu giải thích ngắn gọn"
}}

JSON:"""
    
    def __init__(self, llm_client: Optional[LLMClient] = None):
        """Initialize classifier with optional LLM client."""
        self.llm = llm_client or LLMClient()
        self.classifier_model = Config.get_classifier_model()
        print(f"[RiskClassifier] Initialized with model: {self.classifier_model}")
    
    def classify(self, clause_text: str, use_llm: bool = True) -> Dict:
        """
        Classify clause category and estimate risk level.
        
        Args:
            clause_text: Clause text to classify
            use_llm: If True, use LLM; if False, use rule-based
            
        Returns:
            Dict with category, risk_level, confidence, reasoning
        """
        if use_llm:
            return self._classify_llm(clause_text)
        else:
            return self._classify_rules(clause_text)
    
    def _classify_llm(self, clause_text: str) -> Dict:
        """Classify using LLM (fast classifier model)."""
        prompt = self.CLASSIFICATION_PROMPT.format(
            clause_text=clause_text[:800]  # Limit to 800 chars for speed
        )
        
        try:
            response = self.llm.generate(
                prompt,
                system_prompt=self.SYSTEM_PROMPT,
                model=self.classifier_model,
                temperature=0.0,
                max_tokens=200,
                json_mode=True,
            )
            
            # Parse JSON response
            result = self._parse_response(response)
            result["method"] = "llm"
            return result
            
        except Exception as e:
            print(f"[RiskClassifier] LLM classification failed: {e}")
            # Fallback to rule-based
            return self._classify_rules(clause_text)
    
    def _classify_rules(self, clause_text: str) -> Dict:
        """Classify using rule-based approach (fallback)."""
        text_lower = clause_text.lower()
        
        # Classify category
        category = "other"
        max_matches = 0
        
        for cat, keywords in self.CATEGORY_KEYWORDS.items():
            matches = sum(1 for kw in keywords if kw in text_lower)
            if matches > max_matches:
                max_matches = matches
                category = cat
        
        # Estimate risk level
        risk_level = "low"
        high_risk_count = sum(1 for kw in self.HIGH_RISK_KEYWORDS if kw in text_lower)
        
        if high_risk_count >= 2:
            risk_level = "high"
        elif high_risk_count >= 1 or max_matches == 0:
            risk_level = "medium"
        
        # Confidence based on keyword matches
        confidence = min(0.9, 0.5 + (max_matches * 0.1))
        
        return {
            "category": category,
            "risk_level": risk_level,
            "confidence": confidence,
            "reasoning": f"Rule-based: {max_matches} keyword matches, {high_risk_count} risk indicators",
            "method": "rules"
        }
    
    def _parse_response(self, response: str) -> Dict:
        """Parse LLM JSON response."""
        if not response:
            return self._fallback_result()
        
        # Try to extract JSON
        try:
            # Direct parse
            data = json.loads(response)
            return self._validate_result(data)
        except json.JSONDecodeError:
            # Try to find JSON in response
            json_match = re.search(r'\{[^}]+\}', response)
            if json_match:
                try:
                    data = json.loads(json_match.group())
                    return self._validate_result(data)
                except json.JSONDecodeError:
                    pass
        
        # Fallback
        return self._fallback_result()
    
    def _validate_result(self, data: Dict) -> Dict:
        """Validate and normalize classification result."""
        # Validate category
        category = data.get("category", "other").lower()
        if category not in [c.value for c in ClauseCategory]:
            category = "other"
        
        # Validate risk_level
        risk_level = data.get("risk_level", "medium").lower()
        if risk_level not in [r.value for r in RiskLevel]:
            risk_level = "medium"
        
        # Validate confidence
        confidence = float(data.get("confidence", 0.5))
        confidence = max(0.0, min(1.0, confidence))
        
        return {
            "category": category,
            "risk_level": risk_level,
            "confidence": confidence,
            "reasoning": data.get("reasoning", ""),
        }
    
    @staticmethod
    def _fallback_result() -> Dict:
        """Return fallback result when parsing fails."""
        return {
            "category": "other",
            "risk_level": "medium",
            "confidence": 0.3,
            "reasoning": "Failed to parse LLM response",
        }
    
    def batch_classify(self, clauses: List[str], use_llm: bool = True) -> List[Dict]:
        """
        Classify multiple clauses.
        
        Args:
            clauses: List of clause texts
            use_llm: If True, use LLM; if False, use rule-based
            
        Returns:
            List of classification results
        """
        results = []
        for i, clause in enumerate(clauses):
            print(f"[RiskClassifier] Classifying clause {i+1}/{len(clauses)}...")
            result = self.classify(clause, use_llm=use_llm)
            results.append(result)
        return results


# ==================== INTEGRATION WITH AI SERVICE ====================

def integrate_classifier_with_pipeline(ai_service, use_classifier: bool = True):
    """
    Integrate risk classifier into existing AI service pipeline.
    
    This is an optional optimization that can be enabled via config.
    When enabled:
      1. Classifier runs first (fast, ~500ms)
      2. Full analysis runs only if needed (or for all clauses)
      3. Classifier results can guide analysis focus
    
    Args:
        ai_service: LegalAIService instance
        use_classifier: Enable/disable classifier
    """
    if not use_classifier:
        return ai_service
    
    # Add classifier to service
    ai_service.risk_classifier = RiskClassifier(ai_service.llm_client)
    
    # Wrap analyze_clause to use classifier first
    original_analyze = ai_service.analyze_clause
    
    def analyze_with_classifier(clause_text: str, clause_number: int = 0) -> Dict:
        """Enhanced analysis with pre-classification."""
        # Step 1: Fast classification
        classification = ai_service.risk_classifier.classify(clause_text)
        
        print(f"[Classifier] Clause #{clause_number}: "
              f"category={classification['category']}, "
              f"risk={classification['risk_level']}, "
              f"confidence={classification['confidence']:.2f}")
        
        # Step 2: Full analysis (with classification hints)
        result = original_analyze(clause_text, clause_number)
        
        # Merge classification results
        result["pre_classification"] = classification
        
        # If classifier and full analysis disagree significantly, flag it
        if classification["risk_level"] != result["risk_level"]:
            result["classification_mismatch"] = True
            result["classifier_risk"] = classification["risk_level"]
        
        return result
    
    ai_service.analyze_clause = analyze_with_classifier
    return ai_service


# ==================== STANDALONE USAGE ====================

if __name__ == "__main__":
    """Test risk classifier standalone."""
    print("\n" + "="*60)
    print("🧪 TESTING RISK CLASSIFIER (MODEL 4)")
    print("="*60)
    
    # Test clauses
    test_clauses = [
        "Thời gian thử việc là 90 ngày với mức lương bằng 80% lương chính thức.",
        "Người lao động được nghỉ phép năm 12 ngày/năm, nghỉ lễ theo quy định.",
        "Công ty có quyền thu thập và sử dụng dữ liệu cá nhân của nhân viên.",
        "Thời giờ làm việc là 8 giờ/ngày, 48 giờ/tuần.",
    ]
    
    # Initialize classifier
    classifier = RiskClassifier()
    
    # Test LLM classification
    print("\n📊 LLM Classification:")
    print("─" * 60)
    for i, clause in enumerate(test_clauses, 1):
        print(f"\nClause {i}: {clause[:60]}...")
        result = classifier.classify(clause, use_llm=True)
        print(f"  Category: {result['category']}")
        print(f"  Risk: {result['risk_level']}")
        print(f"  Confidence: {result['confidence']:.2f}")
        print(f"  Reasoning: {result['reasoning']}")
        print(f"  Method: {result['method']}")
    
    # Test rule-based classification
    print("\n\n📋 Rule-based Classification:")
    print("─" * 60)
    for i, clause in enumerate(test_clauses, 1):
        print(f"\nClause {i}: {clause[:60]}...")
        result = classifier.classify(clause, use_llm=False)
        print(f"  Category: {result['category']}")
        print(f"  Risk: {result['risk_level']}")
        print(f"  Confidence: {result['confidence']:.2f}")
        print(f"  Reasoning: {result['reasoning']}")
    
    print("\n" + "="*60)
    print("✅ Test complete")
    print("="*60 + "\n")
