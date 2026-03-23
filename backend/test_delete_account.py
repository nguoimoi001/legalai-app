"""
Test PDPD Compliance - Delete Account Functionality
Tests both user self-delete and admin delete user endpoints
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_user_self_delete():
    """Test user self-delete account endpoint"""
    print("\n" + "="*60)
    print("TEST 1: User Self-Delete Account (PDPD Compliance)")
    print("="*60)
    
    # Login as regular user
    print("\n1. Login as test user...")
    login_response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": "user@example.com", "password": "password123"}
    )
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.text}")
        return
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ Login successful")
    
    # Test 1: Delete with wrong password
    print("\n2. Test delete with wrong password...")
    response = requests.delete(
        f"{BASE_URL}/api/auth/delete-account",
        data={"password": "wrongpassword", "delete_contracts": "false"},
        headers=headers
    )
    
    if response.status_code == 401:
        print("✅ Correctly rejected wrong password")
    else:
        print(f"❌ Should reject wrong password: {response.status_code}")
    
    # Test 2: Delete with correct password (anonymize contracts)
    print("\n3. Test delete account (keep contracts anonymized)...")
    response = requests.delete(
        f"{BASE_URL}/api/auth/delete-account",
        data={"password": "password123", "delete_contracts": "false"},
        headers=headers
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Account deleted successfully")
        print(f"   - Message: {result['message']}")
        print(f"   - Contracts affected: {result['contracts_affected']}")
        print(f"   - Contracts deleted: {result['contracts_deleted']}")
        print(f"   - Note: {result['note']}")
    else:
        print(f"❌ Delete failed: {response.text}")


def test_admin_delete_user():
    """Test admin delete user endpoint"""
    print("\n" + "="*60)
    print("TEST 2: Admin Delete User (PDPD Compliance)")
    print("="*60)
    
    # Login as admin
    print("\n1. Login as admin...")
    login_response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": "admin@legalai.vn", "password": "admin123"}
    )
    
    if login_response.status_code != 200:
        print(f"❌ Admin login failed: {login_response.text}")
        return
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ Admin login successful")
    
    # Get users list
    print("\n2. Get users list...")
    response = requests.get(f"{BASE_URL}/api/admin/users", headers=headers)
    
    if response.status_code != 200:
        print(f"❌ Failed to get users: {response.text}")
        return
    
    users = response.json()
    print(f"✅ Found {len(users)} users")
    
    # Find a non-admin user to delete
    target_user = None
    for user in users:
        if user['role'] != 'admin' and user['username'] != 'admin':
            target_user = user
            break
    
    if not target_user:
        print("⚠️ No non-admin user found to test deletion")
        return
    
    print(f"\n3. Test delete user: {target_user['username']}")
    print(f"   - User ID: {target_user['id']}")
    print(f"   - Contracts: {target_user['contract_count']}")
    
    # Test delete with reason and keep contracts
    response = requests.delete(
        f"{BASE_URL}/api/admin/users/{target_user['id']}?delete_contracts=false&reason=Test+PDPD+compliance",
        headers=headers
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ User deleted successfully")
        print(f"   - Message: {result['message']}")
        print(f"   - Contracts affected: {result['contracts_affected']}")
        print(f"   - Contracts deleted: {result['contracts_deleted']}")
    else:
        print(f"❌ Delete failed: {response.text}")


def test_audit_logs():
    """Test that deletions are logged in audit logs"""
    print("\n" + "="*60)
    print("TEST 3: Verify Audit Logs (Compliance Tracking)")
    print("="*60)
    
    # Login as admin
    print("\n1. Login as admin...")
    login_response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": "admin@legalai.vn", "password": "admin123"}
    )
    
    if login_response.status_code != 200:
        print(f"❌ Admin login failed")
        return
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get audit logs for delete actions
    print("\n2. Get audit logs for delete actions...")
    response = requests.get(
        f"{BASE_URL}/api/admin/audit-logs?action=delete_user_by_admin&limit=10",
        headers=headers
    )
    
    if response.status_code == 200:
        result = response.json()
        logs = result['logs']
        print(f"✅ Found {len(logs)} delete user audit logs")
        
        if logs:
            latest = logs[0]
            print(f"\n   Latest deletion:")
            print(f"   - User: {latest['user_email']}")
            print(f"   - Action: {latest['action']}")
            print(f"   - Details: {json.dumps(latest['details'], indent=6)}")
    else:
        print(f"❌ Failed to get audit logs: {response.text}")


if __name__ == "__main__":
    print("\n🧪 PDPD COMPLIANCE - DELETE ACCOUNT TESTS")
    print("Testing user self-delete and admin delete user functionality")
    
    try:
        # Test user self-delete
        test_user_self_delete()
        
        # Test admin delete user
        test_admin_delete_user()
        
        # Test audit logs
        test_audit_logs()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS COMPLETED")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Test error: {e}")
        import traceback
        traceback.print_exc()
