"""
Risk Scoring Engine
Multi-dimensional risk assessment for contract clauses

Dimensions:
- Legal Risk: Rủi ro vi phạm pháp luật (0-100)
- Dispute Risk: Rủi ro tranh chấp (0-100)
- Business Risk: Rủi ro kinh doanh (0-100)
- Clarity Score: Độ rõ ràng (0-100, higher = clearer)

Overall Risk = Weighted average of dimensions
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Any
from enum import Enum


class RiskCategory(str, Enum):
    """Risk category for display"""
    CRITICAL = "critical"      # 90-100
    HIGH = "high"             # 70-89
    MEDIUM = "medium"         # 40-69
    LOW = "low"              # 20-39
    MINIMAL = "minimal"       # 0-19


@dataclass
class RiskScore:
    """Multi-dimensional risk score"""
    legal_risk: float          # 0-100: Rủi ro vi phạm pháp luật
    dispute_risk: float        # 0-100: Rủi ro tranh chấp
    business_risk: float       # 0-100: Rủi ro kinh doanh
    clarity_score: float       # 0-100: Độ rõ ràng (100 = very clear)
    
    overall_risk: float        # 0-100: Weighted average
    confidence: float          # 0-1: Độ tin cậy của đánh giá
    
    category: RiskCategory     # CRITICAL, HIGH, MEDIUM, LOW, MINIMAL
    
    # Breakdown for transparency
    legal_factors: List[str]
    dispute_factors: List[str]
    business_factors: List[str]
    clarity_factors: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'legal_risk': round(self.legal_risk, 2),
            'dispute_risk': round(self.dispute_risk, 2),
            'business_risk': round(self.business_risk, 2),
            'clarity_score': round(self.clarity_score, 2),
            'overall_risk': round(self.overall_risk, 2),
            'confidence': round(self.confidence, 3),
            'category': self.category.value,
            'breakdown': {
                'legal_factors': self.legal_factors,
                'dispute_factors': self.dispute_factors,
                'business_factors': self.business_factors,
                'clarity_factors': self.clarity_factors
            }
        }


class RiskScoringEngine:
    """
    Calculate multi-dimensional risk scores
    Combines rule-based findings with AI analysis
    """
    
    # Weights for overall risk calculation
    WEIGHTS = {
        'legal_risk': 0.40,      # 40% - Most important
        'dispute_risk': 0.30,    # 30% - Second priority
        'business_risk': 0.20,   # 20% - Business impact
        'clarity': 0.10          # 10% - Clarity (inverted)
    }
    
    def calculate_risk(
        self,
        rule_results: List[Dict],
        ai_analysis: Dict,
        clause_text: str
    ) -> RiskScore:
        """
        Calculate comprehensive risk score
        
        Args:
            rule_results: Results from Rule Engine
            ai_analysis: Analysis from AI/LLM
            clause_text: Original clause text
            
        Returns:
            RiskScore with all dimensions
        """
        # Calculate each dimension
        legal_risk, legal_factors = self._calculate_legal_risk(rule_results, ai_analysis)
        dispute_risk, dispute_factors = self._calculate_dispute_risk(rule_results, ai_analysis)
        business_risk, business_factors = self._calculate_business_risk(rule_results, ai_analysis)
        clarity_score, clarity_factors = self._calculate_clarity_score(rule_results, clause_text)
        
        # Calculate overall risk (weighted average)
        overall_risk = (
            legal_risk * self.WEIGHTS['legal_risk'] +
            dispute_risk * self.WEIGHTS['dispute_risk'] +
            business_risk * self.WEIGHTS['business_risk'] +
            (100 - clarity_score) * self.WEIGHTS['clarity']  # Inverted: low clarity = high risk
        )
        
        # Determine category
        category = self._categorize_risk(overall_risk)
        
        # Calculate confidence
        confidence = self._calculate_confidence(rule_results, ai_analysis)
        
        return RiskScore(
            legal_risk=legal_risk,
            dispute_risk=dispute_risk,
            business_risk=business_risk,
            clarity_score=clarity_score,
            overall_risk=overall_risk,
            confidence=confidence,
            category=category,
            legal_factors=legal_factors,
            dispute_factors=dispute_factors,
            business_factors=business_factors,
            clarity_factors=clarity_factors
        )
    
    def _calculate_legal_risk(
        self,
        rule_results: List[Dict],
        ai_analysis: Dict
    ) -> tuple[float, List[str]]:
        """
        Calculate legal violation risk
        Based on rule findings and AI analysis
        """
        risk = 0.0
        factors = []
        
        # Rule-based legal violations (high priority)
        for result in rule_results:
            if result.get('category') == 'legal_violation' and not result.get('passed'):
                severity = result.get('severity', 'medium')
                
                if severity == 'critical':
                    risk = max(risk, 95)
                    factors.append(f"CRITICAL: {result.get('message', '')}")
                elif severity == 'high':
                    risk = max(risk, 80)
                    factors.append(f"HIGH: {result.get('message', '')}")
                elif severity == 'medium':
                    risk = max(risk, 60)
                    factors.append(f"MEDIUM: {result.get('message', '')}")
        
        # AI-detected legal issues (lower priority)
        if ai_analysis.get('issue_type') == 'legal_violation':
            ai_risk = ai_analysis.get('risk_score', 0.5) * 100
            if ai_risk > risk:
                risk = (risk + ai_risk) / 2  # Average with rule-based
                factors.append(f"AI detected: {ai_analysis.get('explanation', '')[:100]}")
        
        # If no violations found
        if risk == 0:
            factors.append("No legal violations detected")
        
        return risk, factors
    
    def _calculate_dispute_risk(
        self,
        rule_results: List[Dict],
        ai_analysis: Dict
    ) -> tuple[float, List[str]]:
        """
        Calculate risk of disputes
        Based on unclear terms, missing info, ambiguity
        """
        risk = 0.0
        factors = []
        
        # Missing mandatory information increases dispute risk
        missing_count = 0
        for result in rule_results:
            if result.get('category') == 'missing_info' and not result.get('passed'):
                missing_count += 1
                severity = result.get('severity', 'low')
                
                if severity == 'high':
                    risk += 20
                    factors.append(f"Missing critical info: {result.get('message', '')}")
                elif severity == 'medium':
                    risk += 10
                    factors.append(f"Missing info: {result.get('message', '')}")
        
        # Cap at 80 for missing info alone
        risk = min(risk, 80)
        
        # Unclear clauses
        if ai_analysis.get('issue_type') == 'unclear':
            risk = max(risk, 60)
            factors.append("Clause is ambiguous or unclear")
        
        # Calculation errors can lead to disputes
        for result in rule_results:
            if result.get('category') == 'calculation_error':
                risk = max(risk, 50)
                factors.append(f"Calculation issue: {result.get('message', '')}")
        
        if risk == 0:
            factors.append("Terms are clear and complete")
        
        return risk, factors
    
    def _calculate_business_risk(
        self,
        rule_results: List[Dict],
        ai_analysis: Dict
    ) -> tuple[float, List[str]]:
        """
        Calculate business/operational risk
        Impact on company operations, costs, reputation
        """
        risk = 0.0
        factors = []
        
        # Legal violations have business impact
        critical_count = sum(1 for r in rule_results 
                           if r.get('severity') == 'critical' and not r.get('passed'))
        high_count = sum(1 for r in rule_results 
                        if r.get('severity') == 'high' and not r.get('passed'))
        
        if critical_count > 0:
            risk = max(risk, 70)
            factors.append(f"{critical_count} critical issue(s) - high business impact")
        
        if high_count > 0:
            risk = max(risk, 50)
            factors.append(f"{high_count} high-severity issue(s)")
        
        # Missing key information affects operations
        missing_critical = sum(1 for r in rule_results
                             if r.get('category') == 'missing_info' 
                             and r.get('severity') in ['high', 'critical']
                             and not r.get('passed'))
        
        if missing_critical > 0:
            risk = max(risk, 40)
            factors.append(f"Missing {missing_critical} critical field(s)")
        
        # AI assessment of business impact
        if ai_analysis.get('risk_level') == 'high':
            risk = max(risk, 60)
            factors.append("AI assessed high business risk")
        
        if risk == 0:
            factors.append("Minimal business impact")
        
        return risk, factors
    
    def _calculate_clarity_score(
        self,
        rule_results: List[Dict],
        clause_text: str
    ) -> tuple[float, List[str]]:
        """
        Calculate clarity score (0-100, higher = clearer)
        Based on completeness, specificity, readability
        """
        score = 100.0  # Start with perfect clarity
        factors = []
        
        # Missing information reduces clarity
        missing_count = sum(1 for r in rule_results 
                          if r.get('category') == 'missing_info' and not r.get('passed'))
        
        if missing_count > 0:
            penalty = min(missing_count * 10, 40)  # Max 40 point penalty
            score -= penalty
            factors.append(f"Missing {missing_count} piece(s) of information")
        
        # Unclear categorization
        unclear_count = sum(1 for r in rule_results 
                          if r.get('category') == 'unclear' and not r.get('passed'))
        
        if unclear_count > 0:
            score -= unclear_count * 15
            factors.append(f"{unclear_count} unclear term(s)")
        
        # Text length analysis
        word_count = len(clause_text.split())
        if word_count < 20:
            score -= 20
            factors.append("Clause is too brief (lacks detail)")
        elif word_count > 500:
            score -= 10
            factors.append("Clause is very long (may be complex)")
        
        # Ensure score is in valid range
        score = max(0, min(100, score))
        
        if score >= 80:
            factors.append("Clause is clear and well-defined")
        elif score >= 60:
            factors.append("Clause is reasonably clear")
        elif score >= 40:
            factors.append("Clause has some ambiguity")
        else:
            factors.append("Clause is unclear or incomplete")
        
        return score, factors
    
    def _categorize_risk(self, overall_risk: float) -> RiskCategory:
        """Categorize overall risk into levels"""
        if overall_risk >= 90:
            return RiskCategory.CRITICAL
        elif overall_risk >= 70:
            return RiskCategory.HIGH
        elif overall_risk >= 40:
            return RiskCategory.MEDIUM
        elif overall_risk >= 20:
            return RiskCategory.LOW
        else:
            return RiskCategory.MINIMAL
    
    def _calculate_confidence(
        self,
        rule_results: List[Dict],
        ai_analysis: Dict
    ) -> float:
        """
        Calculate confidence in the risk assessment
        Higher when rules and AI agree
        """
        confidence = 0.5  # Base confidence
        
        # Rule-based findings increase confidence
        if rule_results:
            rule_confidence = sum(r.get('confidence', 1.0) for r in rule_results) / len(rule_results)
            confidence += rule_confidence * 0.3
        
        # AI confidence
        ai_confidence = ai_analysis.get('confidence', 0.5)
        confidence += ai_confidence * 0.2
        
        # Agreement between rules and AI increases confidence
        rule_has_issues = any(not r.get('passed') for r in rule_results)
        ai_has_issues = ai_analysis.get('risk_level') in ['high', 'medium']
        
        if rule_has_issues == ai_has_issues:
            confidence += 0.1  # Bonus for agreement
        
        return min(confidence, 1.0)
    
    def get_risk_summary(self, risk_score: RiskScore) -> Dict[str, Any]:
        """
        Get human-readable risk summary
        """
        return {
            'overall_category': risk_score.category.value,
            'overall_score': round(risk_score.overall_risk, 1),
            'confidence': f"{risk_score.confidence * 100:.0f}%",
            'primary_concern': self._get_primary_concern(risk_score),
            'action_required': self._get_action_required(risk_score),
            'dimensions': {
                'legal': {
                    'score': round(risk_score.legal_risk, 1),
                    'level': self._score_to_level(risk_score.legal_risk),
                    'top_factors': risk_score.legal_factors[:3]
                },
                'dispute': {
                    'score': round(risk_score.dispute_risk, 1),
                    'level': self._score_to_level(risk_score.dispute_risk),
                    'top_factors': risk_score.dispute_factors[:3]
                },
                'business': {
                    'score': round(risk_score.business_risk, 1),
                    'level': self._score_to_level(risk_score.business_risk),
                    'top_factors': risk_score.business_factors[:3]
                },
                'clarity': {
                    'score': round(risk_score.clarity_score, 1),
                    'level': self._score_to_level(risk_score.clarity_score, inverted=True),
                    'top_factors': risk_score.clarity_factors[:3]
                }
            }
        }
    
    def _get_primary_concern(self, risk_score: RiskScore) -> str:
        """Identify the primary risk concern"""
        risks = {
            'legal': risk_score.legal_risk,
            'dispute': risk_score.dispute_risk,
            'business': risk_score.business_risk,
            'clarity': 100 - risk_score.clarity_score  # Invert for comparison
        }
        
        primary = max(risks, key=risks.get)
        
        concerns = {
            'legal': 'Legal compliance violation',
            'dispute': 'High risk of disputes',
            'business': 'Significant business impact',
            'clarity': 'Unclear or incomplete terms'
        }
        
        return concerns.get(primary, 'Multiple concerns')
    
    def _get_action_required(self, risk_score: RiskScore) -> str:
        """Recommend action based on risk level"""
        if risk_score.category == RiskCategory.CRITICAL:
            return 'URGENT: Must fix before signing'
        elif risk_score.category == RiskCategory.HIGH:
            return 'RECOMMENDED: Should fix before signing'
        elif risk_score.category == RiskCategory.MEDIUM:
            return 'CONSIDER: Review and improve if possible'
        elif risk_score.category == RiskCategory.LOW:
            return 'OPTIONAL: Minor improvements suggested'
        else:
            return 'ACCEPTABLE: No critical issues'
    
    def _score_to_level(self, score: float, inverted: bool = False) -> str:
        """Convert numeric score to level"""
        if inverted:
            # For clarity: high score = good
            if score >= 80:
                return 'excellent'
            elif score >= 60:
                return 'good'
            elif score >= 40:
                return 'fair'
            else:
                return 'poor'
        else:
            # For risks: high score = bad
            if score >= 70:
                return 'high'
            elif score >= 40:
                return 'medium'
            elif score >= 20:
                return 'low'
            else:
                return 'minimal'
