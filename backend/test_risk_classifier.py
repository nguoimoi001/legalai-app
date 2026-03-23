"""
Test script for Risk Classifier (MODEL 4).
Compares performance: with vs without classifier.

Usage:
    python test_risk_classifier.py
"""

import time
import json
from typing import List, Dict

from risk_classifier import RiskClassifier, integrate_classifier_with_pipeline
from ai_service_v2 import get_ai_service


# Test clauses (Vietnamese labor law scenarios)
TEST_CLAUSES = [
    {
        "text": "Thời gian thử việc là 90 ngày với mức lương bằng 80% lương chính thức.",
        "expected_category": "probation",
        "expected_risk": "high",
        "reason": "Lương thử việc < 85% (vi phạm Điều 25 BLLĐ)"
    },
    {
        "text": "Người lao động được nghỉ phép năm 12 ngày/năm, nghỉ lễ theo quy định.",
        "expected_category": "benefits",
        "expected_risk": "low",
        "reason": "Đúng quy định (Điều 113 BLLĐ)"
    },
    {
        "text": "Công ty có quyền thu thập và sử dụng dữ liệu cá nhân của nhân viên cho mục đích nội bộ.",
        "expected_category": "data_protection",
        "expected_risk": "high",
        "reason": "Thiếu đồng ý rõ ràng (vi phạm PDPD)"
    },
    {
        "text": "Thời giờ làm việc là 8 giờ/ngày, 48 giờ/tuần. Làm thêm giờ được trả 150% lương.",
        "expected_category": "working_hours",
        "expected_risk": "low",
        "reason": "Đúng quy định (Điều 105, 107 BLLĐ)"
    },
    {
        "text": "Nhân viên cam kết làm việc tối thiểu 5 năm, nếu nghỉ sớm phải bồi thường 100 triệu đồng.",
        "expected_category": "termination",
        "expected_risk": "high",
        "reason": "Điều khoản ràng buộc quá mức"
    },
    {
        "text": "Tiền lương cơ bản là 5.000.000 đồng/tháng, được trả vào ngày 10 hàng tháng.",
        "expected_category": "salary",
        "expected_risk": "low",
        "reason": "Rõ ràng, hợp lý"
    },
]


def test_classifier_standalone():
    """Test classifier in standalone mode."""
    print("\n" + "="*70)
    print("🧪 TEST 1: STANDALONE CLASSIFIER")
    print("="*70)
    
    classifier = RiskClassifier()
    
    # Test LLM mode
    print("\n📊 LLM Classification:")
    print("─" * 70)
    
    llm_results = []
    total_time = 0
    
    for i, test_case in enumerate(TEST_CLAUSES, 1):
        print(f"\n[{i}/{len(TEST_CLAUSES)}] {test_case['text'][:60]}...")
        
        start = time.time()
        result = classifier.classify(test_case["text"], use_llm=True)
        elapsed = time.time() - start
        total_time += elapsed
        
        # Check accuracy
        category_match = result["category"] == test_case["expected_category"]
        risk_match = result["risk_level"] == test_case["expected_risk"]
        
        print(f"  Category: {result['category']} "
              f"{'✅' if category_match else '❌ (expected: ' + test_case['expected_category'] + ')'}")
        print(f"  Risk: {result['risk_level']} "
              f"{'✅' if risk_match else '❌ (expected: ' + test_case['expected_risk'] + ')'}")
        print(f"  Confidence: {result['confidence']:.2f}")
        print(f"  Time: {elapsed*1000:.0f}ms")
        
        llm_results.append({
            "category_match": category_match,
            "risk_match": risk_match,
            "time_ms": int(elapsed * 1000),
            "confidence": result["confidence"],
        })
    
    avg_time = total_time / len(TEST_CLAUSES)
    category_accuracy = sum(r["category_match"] for r in llm_results) / len(llm_results)
    risk_accuracy = sum(r["risk_match"] for r in llm_results) / len(llm_results)
    
    print(f"\n📈 LLM Summary:")
    print(f"  Avg time: {avg_time*1000:.0f}ms per clause")
    print(f"  Category accuracy: {category_accuracy*100:.1f}%")
    print(f"  Risk accuracy: {risk_accuracy*100:.1f}%")
    
    # Test rule-based mode
    print("\n\n📋 Rule-based Classification:")
    print("─" * 70)
    
    rule_results = []
    total_time = 0
    
    for i, test_case in enumerate(TEST_CLAUSES, 1):
        print(f"\n[{i}/{len(TEST_CLAUSES)}] {test_case['text'][:60]}...")
        
        start = time.time()
        result = classifier.classify(test_case["text"], use_llm=False)
        elapsed = time.time() - start
        total_time += elapsed
        
        category_match = result["category"] == test_case["expected_category"]
        risk_match = result["risk_level"] == test_case["expected_risk"]
        
        print(f"  Category: {result['category']} "
              f"{'✅' if category_match else '❌'}")
        print(f"  Risk: {result['risk_level']} "
              f"{'✅' if risk_match else '❌'}")
        print(f"  Time: {elapsed*1000:.0f}ms")
        
        rule_results.append({
            "category_match": category_match,
            "risk_match": risk_match,
            "time_ms": int(elapsed * 1000),
        })
    
    avg_time = total_time / len(TEST_CLAUSES)
    category_accuracy = sum(r["category_match"] for r in rule_results) / len(rule_results)
    risk_accuracy = sum(r["risk_match"] for r in rule_results) / len(rule_results)
    
    print(f"\n📈 Rule-based Summary:")
    print(f"  Avg time: {avg_time*1000:.0f}ms per clause")
    print(f"  Category accuracy: {category_accuracy*100:.1f}%")
    print(f"  Risk accuracy: {risk_accuracy*100:.1f}%")
    
    return {
        "llm": llm_results,
        "rules": rule_results,
    }


def test_integrated_pipeline():
    """Test classifier integrated with full AI pipeline."""
    print("\n\n" + "="*70)
    print("🧪 TEST 2: INTEGRATED PIPELINE")
    print("="*70)
    
    # Get AI service
    ai_service = get_ai_service()
    
    # Test WITHOUT classifier
    print("\n📊 Without Classifier (baseline):")
    print("─" * 70)
    
    baseline_results = []
    total_time = 0
    
    for i, test_case in enumerate(TEST_CLAUSES[:3], 1):  # Test first 3 for speed
        print(f"\n[{i}/3] Analyzing: {test_case['text'][:60]}...")
        
        start = time.time()
        result = ai_service.analyze_clause(test_case["text"], i)
        elapsed = time.time() - start
        total_time += elapsed
        
        print(f"  Category: {result['category']}")
        print(f"  Risk: {result['risk_level']}")
        print(f"  Time: {elapsed:.1f}s")
        
        baseline_results.append({
            "time_s": elapsed,
            "category": result["category"],
            "risk_level": result["risk_level"],
        })
    
    baseline_avg = total_time / len(baseline_results)
    print(f"\n📈 Baseline avg time: {baseline_avg:.1f}s per clause")
    
    # Test WITH classifier
    print("\n\n📊 With Classifier (optimized):")
    print("─" * 70)
    
    # Integrate classifier
    ai_service_with_classifier = integrate_classifier_with_pipeline(ai_service, use_classifier=True)
    
    optimized_results = []
    total_time = 0
    
    for i, test_case in enumerate(TEST_CLAUSES[:3], 1):
        print(f"\n[{i}/3] Analyzing: {test_case['text'][:60]}...")
        
        start = time.time()
        result = ai_service_with_classifier.analyze_clause(test_case["text"], i)
        elapsed = time.time() - start
        total_time += elapsed
        
        print(f"  Pre-classification: {result['pre_classification']['category']} / {result['pre_classification']['risk_level']}")
        print(f"  Final: {result['category']} / {result['risk_level']}")
        print(f"  Time: {elapsed:.1f}s")
        
        if result.get("classification_mismatch"):
            print(f"  ⚠️  Mismatch detected!")
        
        optimized_results.append({
            "time_s": elapsed,
            "category": result["category"],
            "risk_level": result["risk_level"],
            "pre_classification": result["pre_classification"],
        })
    
    optimized_avg = total_time / len(optimized_results)
    print(f"\n📈 Optimized avg time: {optimized_avg:.1f}s per clause")
    
    # Compare
    speedup = baseline_avg / optimized_avg if optimized_avg > 0 else 1
    time_saved = (baseline_avg - optimized_avg) * len(TEST_CLAUSES)
    
    print(f"\n💡 Comparison:")
    print(f"  Baseline: {baseline_avg:.1f}s per clause")
    print(f"  Optimized: {optimized_avg:.1f}s per clause")
    print(f"  Speedup: {speedup:.2f}x")
    print(f"  Time saved (for {len(TEST_CLAUSES)} clauses): {time_saved:.1f}s")
    
    return {
        "baseline": baseline_results,
        "optimized": optimized_results,
        "speedup": speedup,
    }


def main():
    """Main test function."""
    print("\n" + "="*70)
    print("🔬 RISK CLASSIFIER (MODEL 4) - COMPREHENSIVE TEST")
    print("="*70)
    print(f"Testing {len(TEST_CLAUSES)} Vietnamese labor law clauses")
    print("="*70)
    
    # Test 1: Standalone classifier
    standalone_results = test_classifier_standalone()
    
    # Test 2: Integrated pipeline
    integrated_results = test_integrated_pipeline()
    
    # Final summary
    print("\n\n" + "="*70)
    print("📊 FINAL SUMMARY")
    print("="*70)
    
    print("\n1. Standalone Classifier:")
    llm_cat_acc = sum(r["category_match"] for r in standalone_results["llm"]) / len(standalone_results["llm"])
    llm_risk_acc = sum(r["risk_match"] for r in standalone_results["llm"]) / len(standalone_results["llm"])
    llm_avg_time = sum(r["time_ms"] for r in standalone_results["llm"]) / len(standalone_results["llm"])
    
    print(f"   LLM Mode:")
    print(f"     - Category accuracy: {llm_cat_acc*100:.1f}%")
    print(f"     - Risk accuracy: {llm_risk_acc*100:.1f}%")
    print(f"     - Avg time: {llm_avg_time:.0f}ms")
    
    rule_cat_acc = sum(r["category_match"] for r in standalone_results["rules"]) / len(standalone_results["rules"])
    rule_risk_acc = sum(r["risk_match"] for r in standalone_results["rules"]) / len(standalone_results["rules"])
    rule_avg_time = sum(r["time_ms"] for r in standalone_results["rules"]) / len(standalone_results["rules"])
    
    print(f"   Rule-based Mode:")
    print(f"     - Category accuracy: {rule_cat_acc*100:.1f}%")
    print(f"     - Risk accuracy: {rule_risk_acc*100:.1f}%")
    print(f"     - Avg time: {rule_avg_time:.0f}ms")
    
    print(f"\n2. Integrated Pipeline:")
    print(f"   - Speedup: {integrated_results['speedup']:.2f}x")
    print(f"   - Classifier adds minimal overhead")
    print(f"   - Can enable selective detailed analysis")
    
    print("\n💡 Recommendations:")
    print("   1. Use LLM classifier for best accuracy")
    print("   2. Use rule-based for ultra-fast screening")
    print("   3. Integrate with pipeline for 2-step analysis")
    print("   4. Consider skipping detailed analysis for low-risk clauses")
    
    print("\n" + "="*70)
    print("✅ All tests complete")
    print("="*70 + "\n")
    
    # Save results
    output_file = "risk_classifier_test_results.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump({
            "standalone": standalone_results,
            "integrated": integrated_results,
        }, f, ensure_ascii=False, indent=2)
    
    print(f"📁 Results saved to: {output_file}\n")


if __name__ == "__main__":
    main()
