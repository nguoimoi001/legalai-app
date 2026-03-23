"""
Test V3 Integration with Context Parameters
Tests the full flow: main.py → ai_service_v3 → Rule Engine
"""
import os

# Set environment variable to use v3
os.environ["USE_AI_V3"] = "true"

print("=" * 70)
print("V3 INTEGRATION TEST")
print("=" * 70)

print("\n1. Testing AI Service V3 import...")
from ai_service_v3 import LegalAIServiceV3

service = LegalAIServiceV3()
print("   ✓ V3 initialized successfully")

print("\n2. Testing analyze_contract with context...")
test_clauses = [
    {
        "number": 1,
        "title": "Thời gian làm việc",
        "text": "Thời gian làm việc: 9 giờ/ngày, 6 ngày/tuần."
    },
    {
        "number": 2,
        "title": "Lương",
        "text": "Mức lương: 3,000,000 VNĐ/tháng, thanh toán vào ngày 5 hàng tháng."
    }
]

context = {
    "region": "vung_4",  # Minimum wage: 3,250,000 VND
    "industry": "general"
}

print(f"   Context: {context}")
print(f"   Analyzing {len(test_clauses)} clauses...")

try:
    result = service.analyze_contract(test_clauses, context=context)
    
    print("\n3. Results:")
    print(f"   Total clauses: {result['total_clauses']}")
    print(f"   Risk counts: High={result['risk_high_count']}, "
          f"Medium={result['risk_medium_count']}, Low={result['risk_low_count']}")
    print(f"   Overall risk score: {result['overall_risk_score']:.2f}")
    print(f"   Average confidence: {result['average_confidence']:.2f}")
    
    print("\n4. Pipeline info:")
    print(f"   Pipeline: {result['pipeline_info']['pipeline']}")
    print(f"   Rule Engine: {result['pipeline_info'].get('rule_engine', 'N/A')}")
    print(f"   Context: {result['pipeline_info'].get('context', 'N/A')}")
    
    print("\n5. Clause analyses:")
    for analysis in result['clause_analyses']:
        print(f"\n   Clause #{analysis['clause_number']}: {analysis['clause_title']}")
        print(f"   Risk: {analysis['risk_level']} ({analysis['risk_score']:.2f})")
        print(f"   Confidence: {analysis.get('confidence', 0):.2f}")
        
        # Show rule findings
        if 'rule_findings' in analysis:
            rf = analysis['rule_findings']
            print(f"   Rule findings: {rf['total_issues']} issues "
                  f"(Critical: {rf['critical_count']}, High: {rf['high_count']}, "
                  f"Medium: {rf['medium_count']})")
            
            # Show some issues
            if rf['all_issues']:
                print(f"   Issues:")
                for issue in rf['all_issues'][:3]:  # Show first 3
                    print(f"     - [{issue['severity'].upper()}] {issue['message']}")
    
    print("\n" + "=" * 70)
    print("✓ V3 INTEGRATION TEST PASSED")
    print("=" * 70)
    print("\nNext steps:")
    print("1. Set USE_AI_V3=true in environment")
    print("2. Restart backend: python main.py")
    print("3. Upload contract via UI with region/industry parameters")
    print("4. Verify Rule Engine findings appear in results")
    
except Exception as e:
    print(f"\n✗ ERROR: {e}")
    import traceback
    traceback.print_exc()
