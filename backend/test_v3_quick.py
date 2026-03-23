"""
Quick test to check if v3 can be imported and run
"""
import sys
import os

print("=" * 60)
print("QUICK TEST: AI Service V3")
print("=" * 60)

try:
    print("\n1. Testing import...")
    from ai_service_v3 import LegalAIServiceV3
    print("   ✓ Import successful")
    
    print("\n2. Testing initialization...")
    service = LegalAIServiceV3()
    print("   ✓ Initialization successful")
    
    print("\n3. Testing Rule Engine...")
    from rules import RuleEngine
    engine = RuleEngine()
    print("   ✓ Rule Engine loaded")
    
    # Test with simple clause
    test_clause = "Thời gian làm việc: 9 giờ/ngày, 6 ngày/tuần. Lương: 3 triệu đồng/tháng."
    print(f"\n4. Testing rule check...")
    print(f"   Clause: {test_clause}")
    
    results = engine.check_clause(test_clause, context={'region': 'vung_4'})
    print(f"   ✓ Found {len(results)} issues")
    
    for result in results:
        if not result.passed:
            print(f"   - [{result.severity.value.upper()}] {result.message}")
    
    print("\n" + "=" * 60)
    print("✓ ALL TESTS PASSED")
    print("=" * 60)
    
except Exception as e:
    print(f"\n✗ ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
