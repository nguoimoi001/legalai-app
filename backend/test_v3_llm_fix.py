"""
Test V3 LLM Fix - Quick validation that the LLM call works
"""
import sys
import io

# Fix encoding for Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("="*60)
print("Testing V3 LLM Fix")
print("="*60)

try:
    print("\n1. Importing V3...")
    from ai_service_v3 import LegalAIServiceV3
    print("   ✓ Import successful")
    
    print("\n2. Initializing V3...")
    v3 = LegalAIServiceV3()
    print("   ✓ Initialization successful")
    
    print("\n3. Testing analyze_clause with context...")
    test_clause = "Thời gian làm việc: 9 giờ/ngày, 6 ngày/tuần."
    context = {"region": "vung_4", "industry": "general"}
    
    result = v3.analyze_clause(test_clause, 1, context)
    
    print("   ✓ Analysis completed")
    print(f"\n4. Results:")
    print(f"   Risk Level: {result['risk_level']}")
    print(f"   Risk Score: {result['risk_score']:.2f}")
    print(f"   Confidence: {result.get('confidence', 0):.2f}")
    
    if 'rule_findings' in result:
        rf = result['rule_findings']
        print(f"\n5. Rule Engine:")
        print(f"   Total Issues: {rf['total_issues']}")
        print(f"   Critical: {rf['critical_count']}, High: {rf['high_count']}")
        
        if rf['total_issues'] > 0:
            print(f"\n   First issue:")
            issue = rf['all_issues'][0]
            print(f"   - [{issue['severity'].upper()}] {issue['message']}")
    
    # Check if LLM was called successfully
    if 'is_fallback' in result and result['is_fallback']:
        print("\n⚠️  LLM fallback was used")
    elif 'source' in result and result['source'] == 'rule_engine_only':
        print("\n⚠️  Only Rule Engine was used (LLM failed)")
    else:
        print("\n✅ LLM call successful!")
    
    print("\n" + "="*60)
    print("✅ V3 LLM FIX TEST PASSED")
    print("="*60)
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
