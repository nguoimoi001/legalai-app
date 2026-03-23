"""Test the complete register flow"""
import requests

BASE_URL = "http://127.0.0.1:8000"

# Step 1: Login as admin to get token
print("Step 1: Login as admin...")
login_response = requests.post(
    f"{BASE_URL}/api/auth/login",
    json={"email": "admin@legalai.vn", "password": "admin123"}
)
print(f"Login status: {login_response.status_code}")
admin_token = login_response.json()["access_token"]

# Step 2: Get all users
print("\nStep 2: Get all users...")
headers = {"Authorization": f"Bearer {admin_token}"}
users_response = requests.get(f"{BASE_URL}/api/admin/users", headers=headers)
print(f"Users status: {users_response.status_code}")

if users_response.status_code == 200:
    users = users_response.json()
    print(f"\nTotal users: {len(users)}")
    
    # Find testuser002
    testuser = next((u for u in users if u["email"] == "testuser002@gmail.com"), None)
    if testuser:
        print("\n✅ testuser002@gmail.com found in database!")
        print(f"   ID: {testuser['id']}")
        print(f"   Name: {testuser['full_name']}")
        print(f"   Role: {testuser['role']}")
        print(f"   Active: {testuser['is_active']}")
    else:
        print("\n❌ testuser002@gmail.com NOT found in database")
        print("\nAll users:")
        for u in users:
            print(f"   - {u['email']} ({u['full_name']})")
else:
    print(f"Error: {users_response.text}")
