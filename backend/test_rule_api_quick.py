"""
Quick test for Rule Management API
Tests all endpoints to verify Phase 2 is working
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def login():
    """Login and get token"""
    print("🔐 Logging in...")
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={
            "email": "adnosnghia211004@gmail.com",
            "password": "AdnosNghia2004@"
        }
    )
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        print(f"✅ Login successful")
        return token
    else:
        print(f"❌ Login failed: {response.status_code}")
        print(response.text)
        return None

def test_get_rules(token):
    """Test GET /api/admin/rules"""
    print("\n📋 Testing GET /api/admin/rules...")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/api/admin/rules", headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success: Found {data['total']} rules")
        if data['rules']:
            rule = data['rules'][0]
            print(f"   - {rule['rule_id']}: {rule['rule_name']} ({rule['severity']})")
        return True
    else:
        print(f"❌ Failed: {response.status_code}")
        print(response.text)
        return False

def test_get_parameters(token):
    """Test GET /api/admin/rules/parameters/"""
    print("\n⚙️  Testing GET /api/admin/rules/parameters/...")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/api/admin/rules/parameters/", headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success: Found {data['total']} parameters")
        for param in data['parameters']:
            print(f"   - {param['param_name']}: {param['param_value']}")
        return True
    else:
        print(f"❌ Failed: {response.status_code}")
        print(response.text)
        return False

def test_rule_test(token):
    """Test POST /api/admin/rules/{id}/test"""
    print("\n🧪 Testing POST /api/admin/rules/SAL001/test...")
    
    headers = {"Authorization": f"Bearer {token}"}
    test_data = {
        "text": "Lương: 3.000.000đ/tháng",
        "context": {"region": "IV"}
    }
    
    response = requests.post(
        f"{BASE_URL}/api/admin/rules/SAL001/test",
        headers=headers,
        json=test_data
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success: Rule test completed")
        print(f"   Test text: {data['test_text']}")
        print(f"   Results: {len(data['results'])} violations found")
        
        if data['results']:
            result = data['results'][0]
            print(f"   - {result['rule_id']}: {result['message']}")
        return True
    else:
        print(f"❌ Failed: {response.status_code}")
        print(response.text)
        return False

def test_statistics(token):
    """Test GET /api/admin/rules/statistics/"""
    print("\n📊 Testing GET /api/admin/rules/statistics/...")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/api/admin/rules/statistics/", headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success: Statistics retrieved")
        print(f"   Total rules: {data['total_rules']}")
        print(f"   Active rules: {data['active_rules']}")
        if 'total_parameters' in data:
            print(f"   Total parameters: {data['total_parameters']}")
        return True
    else:
        print(f"❌ Failed: {response.status_code}")
        print(response.text)
        return False

def test_health(token):
    """Test GET /api/admin/rules/health"""
    print("\n💚 Testing GET /api/admin/rules/health...")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/api/admin/rules/health", headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success: Rule engine is {data['status']}")
        print(f"   Rules loaded: {data['rules_loaded']}")
        print(f"   Active rules: {data['active_rules']}")
        print(f"   Parameters loaded: {data['parameters_loaded']}")
        return True
    else:
        print(f"❌ Failed: {response.status_code}")
        print(response.text)
        return False

def test_create_rule(token):
    """Test POST /api/admin/rules"""
    print("\n➕ Testing POST /api/admin/rules (Create Rule)...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # First, try to delete TEST001 if it exists
    requests.delete(f"{BASE_URL}/api/admin/rules/TEST001", headers=headers)
    
    new_rule = {
        "rule_id": "TEST001",
        "rule_name": "Test Rule - Keyword Check",
        "rule_type": "validation",
        "category": "test",
        "severity": "medium",
        "issue_category": "missing_info",
        "condition_type": "keyword_check",
        "condition_config": {
            "required_keywords": ["test"],
            "optional_keywords": [],
            "min_optional_count": 0
        },
        "message_template": "Missing required keyword: test",
        "legal_reference": "Test Reference",
        "recommendation_template": "Add the keyword 'test' to the clause",
        "is_active": True,
        "execution_order": 999,
        "description": "Test rule for API validation"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/admin/rules",
        headers=headers,
        json=new_rule
    )
    
    if response.status_code == 201:
        data = response.json()
        print(f"✅ Success: Rule created")
        print(f"   Rule ID: {data['rule_id']}")
        print(f"   Rule Name: {data['rule_name']}")
        return True
    else:
        print(f"❌ Failed: {response.status_code}")
        print(response.text)
        return False

def main():
    print("=" * 60)
    print("🚀 RULE MANAGEMENT API - PHASE 2 TEST")
    print("=" * 60)
    
    # Login
    token = login()
    if not token:
        print("\n❌ Cannot proceed without token")
        return
    
    # Run tests
    results = []
    results.append(("Get Rules", test_get_rules(token)))
    results.append(("Get Parameters", test_get_parameters(token)))
    results.append(("Test Rule", test_rule_test(token)))
    results.append(("Statistics", test_statistics(token)))
    results.append(("Health Check", test_health(token)))
    results.append(("Create Rule", test_create_rule(token)))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print("=" * 60)
    print(f"Result: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Phase 2 is working correctly!")
    else:
        print("⚠️  Some tests failed. Check the output above.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
