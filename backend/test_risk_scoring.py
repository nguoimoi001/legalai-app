"""
Test Risk Scoring Engine
"""

from risk_scoring_engine import RiskScoringEngine, RiskCategory
import json


def print_section(title):
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80)


def print_risk_score(risk_score, summary):
    """Print risk score details"""
    print(f"\nOVERALL RISK: {risk_score.overall_risk:.1f}/100 ({risk_score.category.value.upper()})")
    print(f"Confidence: {risk_score.confidence*100:.0f}%")
    print(f"Action: {summary['action_required']}")
    print(f"Primary Concern: {summary['primary_concern']}")
    
    print(f"\nDIMENSIONS:")
    print(f"  Legal Risk:    {risk_score.legal_risk:.1f}/100 ({summary['dimensions']['legal']['level']})")
    print(f"  Dispute Risk:  {risk_score.dispute_risk:.1f}/100 ({summary['dimensions']['dispute']['level']})")
    print(f"  Business Risk: {risk_score.business_risk:.1f}/100 ({summary['dimensions']['business']['level']})")
    print(f"  Clarity Score: {risk_score.clarity_score:.1f}/100 ({summary['dimensions']['clarity']['level']})")
    
    print(f"\nLEGAL FACTORS:")
    for factor in risk_score.legal_factors[:3]:
        print(f"  - {factor}")
    
    print(f"\nDISPUTE FACTORS:")
    for factor in risk_score.dispute_factors[:3]:
        print(f"  - {factor}")
    
    print(f"\nBUSINESS FACTORS:")
    for factor in risk_score.business_factors[:3]:
        print(f"  - {factor}")
    
    print(f"\nCLARITY FACTORS:")
    for factor in risk_score.clarity_factors[:3]:
        print(f"  - {factor}")


def test_critical_violation():
    """Test case: Critical legal violation"""
    print_section("TEST 1: CRITICAL LEGAL VIOLATION")
    
    # Simulate rule results: salary below minimum
    rule_results = [
        {
            'rule_id': 'SAL001',
            'passed': False,
            'severity': 'critical',
            'category': 'legal_violation',
            'message': 'Luong 3,000,000 VND thap hon muc toi thieu 3,250,000 VND',
            'legal_reference': 'Nghi dinh 38/2022/ND-CP',
            'confidence': 1.0
        },
        {
            'rule_id': 'WH001',
            'passed': False,
            'severity': 'high',
            'category': 'legal_violation',
            'message': 'Gio lam viec 54h/tuan vuot qua 48h/tuan',
            'legal_reference': 'Dieu 106 Bo luat Lao dong 2019',
            'confidence': 1.0
        }
    ]
    
    # Simulate AI analysis
    ai_analysis = {
        'risk_level': 'high',
        'risk_score': 0.85,
        'issue_type': 'legal_violation',
        'explanation': 'Hop dong vi pham quy dinh ve luong toi thieu va gio lam viec',
        'confidence': 0.8
    }
    
    clause_text = "Luong: 3 trieu dong/thang. Thoi gian lam viec: 9 gio/ngay, 6 ngay/tuan."
    
    # Calculate risk
    engine = RiskScoringEngine()
    risk_score = engine.calculate_risk(rule_results, ai_analysis, clause_text)
    summary = engine.get_risk_summary(risk_score)
    
    print_risk_score(risk_score, summary)
    
    print("\n" + "-"*80)
    print("EXPECTED: CRITICAL risk due to salary violation")
    print("-"*80)


def test_missing_information():
    """Test case: Missing mandatory information"""
    print_section("TEST 2: MISSING MANDATORY INFORMATION")
    
    rule_results = [
        {
            'rule_id': 'MF001',
            'passed': False,
            'severity': 'high',
            'category': 'missing_info',
            'message': 'Thieu thong tin: ten nguoi lao dong, ten nguoi su dung lao dong',
            'confidence': 1.0
        },
        {
            'rule_id': 'MF002',
            'passed': False,
            'severity': 'medium',
            'category': 'missing_info',
            'message': 'Chua co mo ta cong viec cu the',
            'confidence': 1.0
        },
        {
            'rule_id': 'MF003',
            'passed': False,
            'severity': 'medium',
            'category': 'missing_info',
            'message': 'Chua quy dinh dia diem lam viec',
            'confidence': 1.0
        }
    ]
    
    ai_analysis = {
        'risk_level': 'medium',
        'risk_score': 0.6,
        'issue_type': 'missing_info',
        'explanation': 'Hop dong thieu nhieu thong tin bat buoc',
        'confidence': 0.7
    }
    
    clause_text = "Hop dong lao dong giua cong ty va nhan vien."
    
    engine = RiskScoringEngine()
    risk_score = engine.calculate_risk(rule_results, ai_analysis, clause_text)
    summary = engine.get_risk_summary(risk_score)
    
    print_risk_score(risk_score, summary)
    
    print("\n" + "-"*80)
    print("EXPECTED: HIGH dispute risk due to missing info, but not legal violation")
    print("-"*80)


def test_compliant_clause():
    """Test case: Compliant clause"""
    print_section("TEST 3: COMPLIANT CLAUSE")
    
    rule_results = [
        {
            'rule_id': 'WH001',
            'passed': True,
            'severity': 'high',
            'category': 'legal_violation',
            'message': 'Gio lam viec 40h/tuan phu hop',
            'confidence': 1.0
        },
        {
            'rule_id': 'SAL001',
            'passed': True,
            'severity': 'critical',
            'category': 'legal_violation',
            'message': 'Luong 15,000,000 VND dat muc toi thieu',
            'confidence': 1.0
        }
    ]
    
    ai_analysis = {
        'risk_level': 'low',
        'risk_score': 0.2,
        'issue_type': 'compliant',
        'explanation': 'Hop dong phu hop voi quy dinh phap luat',
        'confidence': 0.85
    }
    
    clause_text = """
    Thoi gian lam viec: 8 gio/ngay, 5 ngay/tuan.
    Luong co ban: 15 trieu VND/thang.
    Phu cap: 2 trieu VND/thang.
    Bao hiem: Dong day du BHXH, BHYT, BHTN.
    Thanh toan: Ngay 5 hang thang.
    """
    
    engine = RiskScoringEngine()
    risk_score = engine.calculate_risk(rule_results, ai_analysis, clause_text)
    summary = engine.get_risk_summary(risk_score)
    
    print_risk_score(risk_score, summary)
    
    print("\n" + "-"*80)
    print("EXPECTED: LOW/MINIMAL risk, high clarity")
    print("-"*80)


def test_mixed_issues():
    """Test case: Mixed issues (violation + missing info)"""
    print_section("TEST 4: MIXED ISSUES")
    
    rule_results = [
        {
            'rule_id': 'WH001',
            'passed': False,
            'severity': 'high',
            'category': 'legal_violation',
            'message': 'Gio lam viec 54h/tuan vuot qua 48h/tuan',
            'confidence': 1.0
        },
        {
            'rule_id': 'MF003',
            'passed': False,
            'severity': 'medium',
            'category': 'missing_info',
            'message': 'Chua quy dinh dia diem lam viec',
            'confidence': 1.0
        },
        {
            'rule_id': 'SAL003',
            'passed': False,
            'severity': 'low',
            'category': 'missing_info',
            'message': 'Chua quy dinh day du cac thanh phan luong',
            'confidence': 1.0
        }
    ]
    
    ai_analysis = {
        'risk_level': 'high',
        'risk_score': 0.75,
        'issue_type': 'legal_violation',
        'explanation': 'Vi pham gio lam viec va thieu mot so thong tin',
        'confidence': 0.75
    }
    
    clause_text = "Thoi gian lam viec: 9 gio/ngay, 6 ngay/tuan. Luong: 10 trieu dong."
    
    engine = RiskScoringEngine()
    risk_score = engine.calculate_risk(rule_results, ai_analysis, clause_text)
    summary = engine.get_risk_summary(risk_score)
    
    print_risk_score(risk_score, summary)
    
    print("\n" + "-"*80)
    print("EXPECTED: HIGH risk (legal violation) + MEDIUM dispute risk (missing info)")
    print("-"*80)


def test_risk_breakdown():
    """Test detailed risk breakdown"""
    print_section("TEST 5: DETAILED RISK BREAKDOWN")
    
    rule_results = [
        {
            'rule_id': 'SAL001',
            'passed': False,
            'severity': 'critical',
            'category': 'legal_violation',
            'message': 'Luong thap hon toi thieu',
            'confidence': 1.0
        }
    ]
    
    ai_analysis = {
        'risk_level': 'high',
        'risk_score': 0.9,
        'issue_type': 'legal_violation',
        'confidence': 0.85
    }
    
    clause_text = "Luong: 3 trieu dong/thang"
    
    engine = RiskScoringEngine()
    risk_score = engine.calculate_risk(rule_results, ai_analysis, clause_text)
    
    print("\nRISK SCORE OBJECT:")
    print(json.dumps(risk_score.to_dict(), indent=2, ensure_ascii=False))
    
    summary = engine.get_risk_summary(risk_score)
    print("\nRISK SUMMARY:")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


def test_weight_calculation():
    """Test weight calculation formula"""
    print_section("TEST 6: WEIGHT CALCULATION VERIFICATION")
    
    engine = RiskScoringEngine()
    
    print("\nWeights:")
    print(f"  Legal Risk:    {engine.WEIGHTS['legal_risk']*100:.0f}%")
    print(f"  Dispute Risk:  {engine.WEIGHTS['dispute_risk']*100:.0f}%")
    print(f"  Business Risk: {engine.WEIGHTS['business_risk']*100:.0f}%")
    print(f"  Clarity:       {engine.WEIGHTS['clarity']*100:.0f}%")
    print(f"  Total:         {sum(engine.WEIGHTS.values())*100:.0f}%")
    
    # Manual calculation example
    legal = 90
    dispute = 60
    business = 50
    clarity = 40  # Low clarity
    
    overall = (
        legal * engine.WEIGHTS['legal_risk'] +
        dispute * engine.WEIGHTS['dispute_risk'] +
        business * engine.WEIGHTS['business_risk'] +
        (100 - clarity) * engine.WEIGHTS['clarity']
    )
    
    print(f"\nExample Calculation:")
    print(f"  Legal Risk: {legal} × 0.40 = {legal * 0.40}")
    print(f"  Dispute Risk: {dispute} × 0.30 = {dispute * 0.30}")
    print(f"  Business Risk: {business} × 0.20 = {business * 0.20}")
    print(f"  Clarity Penalty: {100-clarity} × 0.10 = {(100-clarity) * 0.10}")
    print(f"  Overall Risk: {overall:.1f}")


if __name__ == "__main__":
    print("\n" + "="*80)
    print("  RISK SCORING ENGINE - TESTING")
    print("="*80)
    
    test_critical_violation()
    test_missing_information()
    test_compliant_clause()
    test_mixed_issues()
    test_risk_breakdown()
    test_weight_calculation()
    
    print("\n" + "="*80)
    print("  TESTING COMPLETE")
    print("="*80 + "\n")
