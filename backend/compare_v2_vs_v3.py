"""
A/B Testing: Compare AI Service V2 vs V3
Measures accuracy, hallucination, false positives, and performance
"""
import time
import json
import sys
import io
from typing import Dict, List
from dataclasses import dataclass, asdict

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Test clauses with known issues
TEST_CLAUSES = [
    {
        "number": 1,
        "title": "Giờ làm việc vi phạm",
        "text": "Thời gian làm việc: 9 giờ/ngày, 6 ngày/tuần.",
        "expected_issues": ["working_hours_violation"],
        "expected_risk": "high"
    },
    {
        "number": 2,
        "title": "Lương thấp hơn tối thiểu",
        "text": "Mức lương: 3,000,000 VNĐ/tháng, thanh toán vào ngày 5 hàng tháng.",
        "expected_issues": ["salary_below_minimum"],
        "expected_risk": "high"
    },
    {
        "number": 3,
        "title": "Thiếu thông tin",
        "text": "Nhân viên sẽ làm việc tại văn phòng.",
        "expected_issues": ["missing_info"],
        "expected_risk": "medium"
    },
    {
        "number": 4,
        "title": "Điều khoản hợp lệ",
        "text": "Thời gian làm việc: 8 giờ/ngày, 5 ngày/tuần. Mức lương: 15,000,000 VNĐ/tháng. Nhân viên Nguyễn Văn A làm việc tại 123 Đường ABC, Hà Nội với vị trí Lập trình viên.",
        "expected_issues": [],
        "expected_risk": "low"
    },
    {
        "number": 5,
        "title": "Thử việc quá dài",
        "text": "Thời gian thử việc là 8 tháng với mức lương bằng 80% lương chính thức.",
        "expected_issues": ["probation_too_long"],
        "expected_risk": "medium"
    }
]

@dataclass
class ComparisonMetrics:
    """Metrics for comparison"""
    version: str
    total_clauses: int
    
    # Accuracy metrics
    correct_risk_level: int
    correct_issue_detection: int
    false_positives: int
    false_negatives: int
    
    # Risk distribution
    risk_high_count: int
    risk_medium_count: int
    risk_low_count: int
    
    # Performance
    total_time_seconds: float
    avg_time_per_clause: float
    
    # Confidence
    avg_confidence: float
    
    # V3 specific
    rule_engine_detections: int = 0
    calculation_errors_fixed: int = 0
    
    def accuracy_rate(self) -> float:
        """Overall accuracy rate"""
        total_checks = self.total_clauses * 2  # risk level + issue detection
        correct = self.correct_risk_level + self.correct_issue_detection
        return (correct / total_checks) * 100 if total_checks > 0 else 0
    
    def false_positive_rate(self) -> float:
        """False positive rate"""
        total = self.total_clauses
        return (self.false_positives / total) * 100 if total > 0 else 0
    
    def false_negative_rate(self) -> float:
        """False negative rate"""
        total = self.total_clauses
        return (self.false_negatives / total) * 100 if total > 0 else 0


def analyze_with_v2(clauses: List[Dict]) -> Dict:
    """Analyze with V2 (RAG only)"""
    print("\n" + "="*70)
    print("ANALYZING WITH V2 (RAG Only)")
    print("="*70)
    
    from ai_service_v2 import get_ai_service
    service = get_ai_service()
    
    start_time = time.time()
    result = service.analyze_contract(clauses)
    elapsed = time.time() - start_time
    
    result['elapsed_time'] = elapsed
    return result


def analyze_with_v3(clauses: List[Dict], context: Dict) -> Dict:
    """Analyze with V3 (Hybrid: Rule Engine + RAG)"""
    print("\n" + "="*70)
    print("ANALYZING WITH V3 (Hybrid: Rule Engine + RAG)")
    print("="*70)
    
    from ai_service_v3 import LegalAIServiceV3
    service = LegalAIServiceV3()
    
    start_time = time.time()
    result = service.analyze_contract(clauses, context=context)
    elapsed = time.time() - start_time
    
    result['elapsed_time'] = elapsed
    return result


def evaluate_results(result: Dict, test_clauses: List[Dict], version: str) -> ComparisonMetrics:
    """Evaluate results against expected outcomes"""
    metrics = ComparisonMetrics(
        version=version,
        total_clauses=len(test_clauses),
        correct_risk_level=0,
        correct_issue_detection=0,
        false_positives=0,
        false_negatives=0,
        risk_high_count=result['risk_high_count'],
        risk_medium_count=result['risk_medium_count'],
        risk_low_count=result['risk_low_count'],
        total_time_seconds=result['elapsed_time'],
        avg_time_per_clause=result['elapsed_time'] / len(test_clauses),
        avg_confidence=result['average_confidence']
    )
    
    # Evaluate each clause
    for i, analysis in enumerate(result['clause_analyses']):
        expected = test_clauses[i]
        
        # Check risk level
        if analysis['risk_level'] == expected['expected_risk']:
            metrics.correct_risk_level += 1
        
        # Check issue detection
        detected_issues = []
        explanation = analysis.get('explanation', '').lower()
        
        # Check for specific issues in explanation
        if 'giờ làm việc' in explanation and ('vượt' in explanation or 'quá' in explanation):
            detected_issues.append('working_hours_violation')
        if 'lương' in explanation and ('thấp' in explanation or 'tối thiểu' in explanation):
            detected_issues.append('salary_below_minimum')
        if 'thiếu' in explanation or 'chưa' in explanation:
            detected_issues.append('missing_info')
        if 'thử việc' in explanation and ('dài' in explanation or 'quá' in explanation):
            detected_issues.append('probation_too_long')
        
        # Check if expected issues were detected
        expected_issues = set(expected['expected_issues'])
        detected_issues_set = set(detected_issues)
        
        if expected_issues == detected_issues_set:
            metrics.correct_issue_detection += 1
        
        # False positives: detected issues that shouldn't be there
        if not expected_issues and detected_issues_set:
            metrics.false_positives += 1
        
        # False negatives: missed expected issues
        if expected_issues and not detected_issues_set:
            metrics.false_negatives += 1
        
        # V3 specific: count rule engine detections
        if version == "V3" and 'rule_findings' in analysis:
            rf = analysis['rule_findings']
            if rf['total_issues'] > 0:
                metrics.rule_engine_detections += 1
                
                # Check if rule engine fixed calculation errors
                for issue in rf.get('all_issues', []):
                    if 'giờ làm việc' in issue.get('message', '').lower():
                        metrics.calculation_errors_fixed += 1
    
    return metrics


def print_comparison(v2_metrics: ComparisonMetrics, v3_metrics: ComparisonMetrics):
    """Print detailed comparison"""
    print("\n" + "="*70)
    print("COMPARISON RESULTS: V2 vs V3")
    print("="*70)
    
    print("\n📊 ACCURACY METRICS")
    print("-" * 70)
    print(f"{'Metric':<40} {'V2':<15} {'V3':<15}")
    print("-" * 70)
    print(f"{'Overall Accuracy':<40} {v2_metrics.accuracy_rate():>6.1f}% {v3_metrics.accuracy_rate():>14.1f}%")
    print(f"{'Correct Risk Level':<40} {v2_metrics.correct_risk_level}/{v2_metrics.total_clauses} {v3_metrics.correct_risk_level}/{v3_metrics.total_clauses:>13}")
    print(f"{'Correct Issue Detection':<40} {v2_metrics.correct_issue_detection}/{v2_metrics.total_clauses} {v3_metrics.correct_issue_detection}/{v3_metrics.total_clauses:>13}")
    print(f"{'False Positive Rate':<40} {v2_metrics.false_positive_rate():>6.1f}% {v3_metrics.false_positive_rate():>14.1f}%")
    print(f"{'False Negative Rate':<40} {v2_metrics.false_negative_rate():>6.1f}% {v3_metrics.false_negative_rate():>14.1f}%")
    
    print("\n📈 RISK DISTRIBUTION")
    print("-" * 70)
    print(f"{'Risk Level':<40} {'V2':<15} {'V3':<15}")
    print("-" * 70)
    print(f"{'High Risk':<40} {v2_metrics.risk_high_count:>14} {v3_metrics.risk_high_count:>14}")
    print(f"{'Medium Risk':<40} {v2_metrics.risk_medium_count:>14} {v3_metrics.risk_medium_count:>14}")
    print(f"{'Low Risk':<40} {v2_metrics.risk_low_count:>14} {v3_metrics.risk_low_count:>14}")
    
    print("\n⚡ PERFORMANCE")
    print("-" * 70)
    print(f"{'Metric':<40} {'V2':<15} {'V3':<15}")
    print("-" * 70)
    print(f"{'Total Time':<40} {v2_metrics.total_time_seconds:>10.1f}s {v3_metrics.total_time_seconds:>13.1f}s")
    print(f"{'Avg Time per Clause':<40} {v2_metrics.avg_time_per_clause:>10.1f}s {v3_metrics.avg_time_per_clause:>13.1f}s")
    print(f"{'Average Confidence':<40} {v2_metrics.avg_confidence:>13.2f} {v3_metrics.avg_confidence:>14.2f}")
    
    print("\n🎯 V3 SPECIFIC IMPROVEMENTS")
    print("-" * 70)
    print(f"Rule Engine Detections: {v3_metrics.rule_engine_detections}/{v3_metrics.total_clauses} clauses")
    print(f"Calculation Errors Fixed: {v3_metrics.calculation_errors_fixed}")
    
    print("\n📊 IMPROVEMENT SUMMARY")
    print("-" * 70)
    accuracy_improvement = v3_metrics.accuracy_rate() - v2_metrics.accuracy_rate()
    fp_improvement = v2_metrics.false_positive_rate() - v3_metrics.false_positive_rate()
    fn_improvement = v2_metrics.false_negative_rate() - v3_metrics.false_negative_rate()
    confidence_improvement = v3_metrics.avg_confidence - v2_metrics.avg_confidence
    
    print(f"Accuracy Improvement: {accuracy_improvement:+.1f}%")
    print(f"False Positive Reduction: {fp_improvement:+.1f}%")
    print(f"False Negative Reduction: {fn_improvement:+.1f}%")
    print(f"Confidence Improvement: {confidence_improvement:+.2f}")
    
    # Overall verdict
    print("\n" + "="*70)
    if accuracy_improvement > 0 and fp_improvement > 0:
        print("✅ V3 SHOWS SIGNIFICANT IMPROVEMENT")
        print("   Recommendation: Enable V3 in production")
    elif accuracy_improvement > 0:
        print("✅ V3 SHOWS MODERATE IMPROVEMENT")
        print("   Recommendation: Continue testing with more contracts")
    else:
        print("⚠️  V3 NEEDS MORE TUNING")
        print("   Recommendation: Review and adjust rules/weights")
    print("="*70)


def save_results(v2_metrics: ComparisonMetrics, v3_metrics: ComparisonMetrics, filename: str = "v2_vs_v3_comparison.json"):
    """Save comparison results to JSON"""
    results = {
        "test_date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "test_clauses_count": len(TEST_CLAUSES),
        "v2_metrics": asdict(v2_metrics),
        "v3_metrics": asdict(v3_metrics),
        "improvements": {
            "accuracy": v3_metrics.accuracy_rate() - v2_metrics.accuracy_rate(),
            "false_positive_reduction": v2_metrics.false_positive_rate() - v3_metrics.false_positive_rate(),
            "false_negative_reduction": v2_metrics.false_negative_rate() - v3_metrics.false_negative_rate(),
            "confidence_boost": v3_metrics.avg_confidence - v2_metrics.avg_confidence
        }
    }
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 Results saved to: {filename}")


def main():
    """Main comparison function"""
    print("="*70)
    print("A/B TESTING: AI SERVICE V2 vs V3")
    print("="*70)
    print(f"\nTest clauses: {len(TEST_CLAUSES)}")
    print("Context: region=vung_4, industry=general")
    
    # Prepare test data
    clauses_for_analysis = [
        {
            "number": tc["number"],
            "title": tc["title"],
            "text": tc["text"]
        }
        for tc in TEST_CLAUSES
    ]
    
    context = {"region": "vung_4", "industry": "general"}
    
    try:
        # Analyze with V2
        print("\n" + "="*70)
        print("STEP 1: Analyzing with V2...")
        print("="*70)
        v2_result = analyze_with_v2(clauses_for_analysis)
        v2_metrics = evaluate_results(v2_result, TEST_CLAUSES, "V2")
        print(f"✓ V2 analysis complete ({v2_result['elapsed_time']:.1f}s)")
        
        # Analyze with V3
        print("\n" + "="*70)
        print("STEP 2: Analyzing with V3...")
        print("="*70)
        v3_result = analyze_with_v3(clauses_for_analysis, context)
        v3_metrics = evaluate_results(v3_result, TEST_CLAUSES, "V3")
        print(f"✓ V3 analysis complete ({v3_result['elapsed_time']:.1f}s)")
        
        # Print comparison
        print_comparison(v2_metrics, v3_metrics)
        
        # Save results
        save_results(v2_metrics, v3_metrics)
        
        print("\n✅ COMPARISON COMPLETE")
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
