"""Test health endpoint"""
import requests

# Login
response = requests.post(
    "http://localhost:8000/api/auth/login",
    json={
        "email": "adnosnghia211004@gmail.com",
        "password": "AdnosNghia2004@"
    }
)

token = response.json()["access_token"]
print(f"Token: {token[:20]}...")

# Test health endpoint
headers = {"Authorization": f"Bearer {token}"}

print("\nTesting: GET /api/admin/rules/health")
response = requests.get("http://localhost:8000/api/admin/rules/health", headers=headers)
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")

# Try without trailing slash
print("\nTesting: GET /api/admin/rules/health/")
response = requests.get("http://localhost:8000/api/admin/rules/health/", headers=headers)
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")

# List all routes
print("\nTesting: GET /openapi.json")
response = requests.get("http://localhost:8000/openapi.json")
if response.status_code == 200:
    openapi = response.json()
    print("\nRule management routes:")
    for path in openapi.get("paths", {}).keys():
        if "rule" in path.lower():
            print(f"  {path}")
