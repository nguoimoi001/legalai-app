"""
Test script for Rule Management API
Tests CRUD operations and rule engine integration
"""

import requests
import json

# Configuration
BASE_URL = "http://localhost:8000"
API_URL = f"{BASE_URL}/api/admin/rules"

# Test credentials (admin user)
ADMIN_EMAIL = "admin@legalai.com"
ADMIN_PASSWORD = "admin123"

def get_auth_token():
    """Login and get JWT token"""
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}
    )
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        print(f"✅ Logged in successfully")
        return token
    else:
        print(f"❌ Login failed: {response.text}")
        return None

def get_headers(token):
    """Get headers with auth token"""
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

# =====================================================
# TEST FUNCTIONS
# =====================================================

def test_get_rules(token):
    """Test GET /api/admin/rules"""
    print("\n" + "="*60)
    print("TEST 1: Get all rules")
    print("="*60)
    
    response = requests.get(API_URL, headers=get_headers(token))
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success: Found {data['total']} rules")
        print(f"   First 3 rules:")
        for rule in data['rules'][:3]:
            print(f"   - {rule['rule_id']}: {rule['rule_name']} ({rule['severity']})")
        return True
    else:
        print(f"❌ Failed: {response.status_code} - {response.text}")
        return False

def test_get_rule_by_id(token, rule_id="SAL001"):
    """Test GET /api/admin/rules/{rule_id}"""
    print("\n" + "="*60)
    print(f"TEST 2: Get rule by ID ({rule_id})")
    print("="*60)
    
    response = requests.get(f"{API_URL}/{rule_id}", headers=get_headers(token))
    
    if response.status_code == 200:
        rule = response.json()
        print(f"✅ Success: {rule['rule_name']}")
        print(f"   Severity: {rule['severity']}")
        print(f"   Category: {rule['category']}")
        print(f"   Active: {rule['is_active']}")
        print(f"   Message: {rule['message_template'][:80]}...")
        return True
    else:
        print(f"❌ Failed: {response.status_code} - {response.text}")
        return False

def test_create_rule(token):
    """Test POST /api/admin/rules"""
    print("\n" + "="*60)
    print("TEST 3: Create new rule")
    print("="*60)
    
    new_rule = {
        "rule_id": "TEST001",
        "rule_name": "Test Rule - Minimum Contract Duration",
        "rule_type": "validation",
        "category": "contract_terms",
        "severity": "medium",
        "issue_category": "missing_info",
        "condition_type": "keyword_check",
        "condition_config": {
            "required_keywords": [],
            "optional_keywords": ["thời hạn", "thời gian", "duration"],
            "min_optional_count": 1
        },
        "message_template": "Thiếu thông tin về thời hạn hợp đồng",
        "legal_reference": "Điều 16 Bộ luật Lao động 2019",
        "recommendation_template": "Quy định rõ thời hạn hợp đồng",
        "execution_order": 50,
        "description": "Test rule created by API test script"
    }
    
    response = requests.post(
        API_URL,
        headers=get_headers(token),
        json=new_rule
    )
    
    if response.status_code == 201:
        rule = response.json()
        print(f"✅ Success: Created rule {rule['rule_id']}")
        print(f"   Name: {rule['rule_name']}")
        print(f"   Active: {rule['is_active']}")
        return True
    else:
        print(f"❌ Failed: {response.status_code} - {response.text}")
        return False

def test_update_rule(token, rule_id="TEST001"):
    """Test PUT /api/admin/rules/{rule_id}"""
    print("\n" + "="*60)
    print(f"TEST 4: Update rule ({rule_id})")
    print("="*60)
    
    update_data = {
        "severity": "high",
        "description": "Updated by API test script"
    }
    
    response = requests.put(
        f"{API_URL}/{rule_id}",
        headers=get_headers(token),
        json=update_data
    )
    
    if response.status_code == 200:
        rule = response.json()
        print(f"✅ Success: Updated rule {rule['rule_id']}")
        print(f"   New severity: {rule['severity']}")
        print(f"   Description: {rule['description']}")
        return True
    else:
        print(f"❌ Failed: {response.status_code} - {response.text}")
        return False

def test_toggle_rule(token, rule_id="TEST001"):
    """Test PATCH /api/admin/rules/{rule_id}/toggle"""
    print("\n" + "="*60)
    print(f"TEST 5: Toggle rule active status ({rule_id})")
    print("="*60)
    
    # Deactivate
    response = requests.patch(
        f"{API_URL}/{rule_id}/toggle?is_active=false",
        headers=get_headers(token)
    )
    
    if response.status_code == 200:
        print(f"✅ Success: Deactivated rule {rule_id}")
        
        # Activate again
        response = requests.patch(
            f"{API_URL}/{rule_id}/toggle?is_active=true",
            headers=get_headers(token)
        )
        
        if response.status_code == 200:
            print(f"✅ Success: Activated rule {rule_id}")
            return True
    
    print(f"❌ Failed: {response.status_code} - {response.text}")
    return False

def test_test_rule(token, rule_id="SAL001"):
    """Test POST /api/admin/rules/{rule_id}/test"""
    print("\n" + "="*60)
    print(f"TEST 6: Test rule with sample text ({rule_id})")
    print("="*60)
    
    test_data = {
        "text": "Lương: 3.000.000đ/tháng",
        "context": {"region": "IV"}
    }
    
    response = requests.post(
        f"{API_URL}/{rule_id}/test",
        headers=get_headers(token),
        json=test_data
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Success: Tested rule {rule_id}")
        print(f"   Test text: {result['test_text']}")
        print(f"   Results: {len(result['results'])} issues found")
        
        for r in result['results']:
            print(f"   - {r['severity']}: {r['message']}")
        
        return True
    else:
        print(f"❌ Failed: {response.status_code} - {response.text}")
        return False

def test_get_parameters(token):
    """Test GET /api/admin/rules/parameters"""
    print("\n" + "="*60)
    print("TEST 7: Get all parameters")
    print("="*60)
    
    response = requests.get(f"{API_URL}/parameters/", headers=get_headers(token))
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success: Found {data['total']} parameters")
        for param in data['parameters']:
            print(f"   - {param['param_name']}: {param['param_value']}")
        return True
    else:
        print(f"❌ Failed: {response.status_code} - {response.text}")
        return False

def test_update_parameter(token, param_name="max_working_hours_per_week"):
    """Test PUT /api/admin/rules/parameters/{param_name}"""
    print("\n" + "="*60)
    print(f"TEST 8: Update parameter ({param_name})")
    print("="*60)
    
    # Get current value
    response = requests.get(
        f"{API_URL}/parameters/{param_name}",
        headers=get_headers(token)
    )
    
    if response.status_code == 200:
        current = response.json()
        print(f"   Current value: {current['param_value']}")
        
        # Update (keep same value for safety)
        update_data = {
            "param_value": current['param_value'],
            "description": "Updated by API test script"
        }
        
        response = requests.put(
            f"{API_URL}/parameters/{param_name}",
            headers=get_headers(token),
            json=update_data
        )
        
        if response.status_code == 200:
            updated = response.json()
            print(f"✅ Success: Updated parameter {param_name}")
            print(f"   New description: {updated['description']}")
            return True
    
    print(f"❌ Failed: {response.status_code} - {response.text}")
    return False

def test_get_statistics(token):
    """Test GET /api/admin/rules/statistics"""
    print("\n" + "="*60)
    print("TEST 9: Get rule statistics")
    print("="*60)
    
    response = requests.get(f"{API_URL}/statistics/", headers=get_headers(token))
    
    if response.status_code == 200:
        stats = response.json()
        print(f"✅ Success: Retrieved statistics")
        print(f"   Total rules: {stats['total_rules']}")
        print(f"   Active: {stats['active_rules']}")
        print(f"   Inactive: {stats['inactive_rules']}")
        print(f"   System rules: {stats['system_rules']}")
        print(f"   Custom rules: {stats['custom_rules']}")
        print(f"   By category: {stats['by_category']}")
        return True
    else:
        print(f"❌ Failed: {response.status_code} - {response.text}")
        return False

def test_delete_rule(token, rule_id="TEST001"):
    """Test DELETE /api/admin/rules/{rule_id}"""
    print("\n" + "="*60)
    print(f"TEST 10: Delete rule ({rule_id})")
    print("="*60)
    
    response = requests.delete(
        f"{API_URL}/{rule_id}",
        headers=get_headers(token)
    )
    
    if response.status_code == 200:
        print(f"✅ Success: Deleted rule {rule_id}")
        return True
    else:
        print(f"❌ Failed: {response.status_code} - {response.text}")
        return False

def test_health_check(token):
    """Test GET /api/admin/rules/health"""
    print("\n" + "="*60)
    print("TEST 11: Rule engine health check")
    print("="*60)
    
    response = requests.get(f"{API_URL}/health", headers=get_headers(token))
    
    if response.status_code == 200:
        health = response.json()
        print(f"✅ Success: Rule engine is {health['status']}")
        print(f"   Rules loaded: {health['rules_loaded']}")
        print(f"   Parameters loaded: {health['parameters_loaded']}")
        print(f"   Active rules: {health['active_rules']}")
        return True
    else:
        print(f"❌ Failed: {response.status_code} - {response.text}")
        return False

# =====================================================
# MAIN TEST RUNNER
# =====================================================

def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("RULE MANAGEMENT API TEST SUITE")
    print("="*60)
    
    # Login
    token = get_auth_token()
    if not token:
        print("\n❌ Cannot proceed without authentication")
        return
    
    # Run tests
    results = []
    
    results.append(("Get Rules", test_get_rules(token)))
    results.append(("Get Rule by ID", test_get_rule_by_id(token)))
    results.append(("Create Rule", test_create_rule(token)))
    results.append(("Update Rule", test_update_rule(token)))
    results.append(("Toggle Rule", test_toggle_rule(token)))
    results.append(("Test Rule", test_test_rule(token)))
    results.append(("Get Parameters", test_get_parameters(token)))
    results.append(("Update Parameter", test_update_parameter(token)))
    results.append(("Get Statistics", test_get_statistics(token)))
    results.append(("Health Check", test_health_check(token)))
    results.append(("Delete Rule", test_delete_rule(token)))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print(f"\n{passed}/{total} tests passed ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 All tests passed!")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")

if __name__ == "__main__":
    run_all_tests()
