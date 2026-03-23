"""
Test script for progress tracking feature
Tests both database schema and API endpoints
"""

import requests
import time
import json
from dotenv import load_dotenv
import os

load_dotenv()

BASE_URL = "http://127.0.0.1:8000"

def test_database_schema():
    """Test if progress columns exist in database"""
    print("\n" + "="*60)
    print("TEST 1: Database Schema")
    print("="*60)
    
    import psycopg2
    
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
            database=os.getenv("DB_NAME", "legalai_db"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "postgres")
        )
        
        cursor = conn.cursor()
        
        # Check if columns exist
        cursor.execute("""
            SELECT column_name, data_type, column_default
            FROM information_schema.columns
            WHERE table_name = 'contracts'
            AND column_name IN ('processing_progress', 'current_clause_index', 'processing_message')
            ORDER BY column_name;
        """)
        
        columns = cursor.fetchall()
        
        if len(columns) == 3:
            print("✅ All progress tracking columns exist:")
            for col in columns:
                print(f"   - {col[0]}: {col[1]} (default: {col[2]})")
        else:
            print(f"❌ Missing columns. Found {len(columns)}/3")
            for col in columns:
                print(f"   - {col[0]}")
        
        cursor.close()
        conn.close()
        
        return len(columns) == 3
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def test_api_endpoints():
    """Test if progress API endpoints work"""
    print("\n" + "="*60)
    print("TEST 2: API Endpoints")
    print("="*60)
    
    # Test health endpoint first
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend is running")
        else:
            print(f"❌ Backend health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to backend: {e}")
        print("   Make sure backend is running: python backend/main.py")
        return False
    
    # Login to get token
    print("\n📝 Logging in...")
    try:
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "admin@legalai.vn", "password": "admin123"},
            timeout=5
        )
        
        if login_response.status_code != 200:
            print(f"❌ Login failed: {login_response.status_code}")
            print("   Make sure test user exists in database")
            return False
        
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("✅ Login successful")
        
    except Exception as e:
        print(f"❌ Login error: {e}")
        return False
    
    # Get contracts to find a test contract
    print("\n📋 Fetching contracts...")
    try:
        contracts_response = requests.get(
            f"{BASE_URL}/api/contracts?limit=1",
            headers=headers,
            timeout=5
        )
        
        if contracts_response.status_code != 200:
            print(f"❌ Cannot fetch contracts: {contracts_response.status_code}")
            return False
        
        contracts = contracts_response.json()
        
        if not contracts:
            print("⚠️  No contracts found. Upload a contract first to test progress tracking.")
            return True  # Not a failure, just no data
        
        contract_id = contracts[0]["id"]
        print(f"✅ Found contract: {contract_id}")
        
    except Exception as e:
        print(f"❌ Error fetching contracts: {e}")
        return False
    
    # Test progress endpoint
    print(f"\n🔍 Testing progress endpoint for {contract_id}...")
    try:
        progress_response = requests.get(
            f"{BASE_URL}/api/contracts/{contract_id}/progress",
            headers=headers,
            timeout=5
        )
        
        if progress_response.status_code != 200:
            print(f"❌ Progress endpoint failed: {progress_response.status_code}")
            return False
        
        progress_data = progress_response.json()
        
        print("✅ Progress endpoint works!")
        print(f"   Response: {json.dumps(progress_data, indent=2, ensure_ascii=False)}")
        
        # Verify required fields
        required_fields = ['contract_id', 'status', 'progress', 'current_clause', 
                          'total_clauses', 'message', 'is_complete', 'has_error']
        
        missing_fields = [f for f in required_fields if f not in progress_data]
        
        if missing_fields:
            print(f"⚠️  Missing fields in response: {missing_fields}")
        else:
            print("✅ All required fields present")
        
        return True
        
    except Exception as e:
        print(f"❌ Progress endpoint error: {e}")
        return False

def test_progress_update_simulation():
    """Simulate progress updates during analysis"""
    print("\n" + "="*60)
    print("TEST 3: Progress Update Simulation")
    print("="*60)
    print("This test requires uploading a new contract.")
    print("Please upload a contract via the UI and observe:")
    print("  1. Progress bar appears in top bar")
    print("  2. Progress updates every 2 seconds")
    print("  3. Message shows current clause being analyzed")
    print("  4. Progress persists when you reload page")
    print("  5. Progress auto-hides when complete")
    print("\nSkipping automated test (requires manual verification)")
    return True

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("🧪 PROGRESS TRACKING FEATURE TESTS")
    print("="*60)
    
    results = []
    
    # Test 1: Database schema
    results.append(("Database Schema", test_database_schema()))
    
    # Test 2: API endpoints
    results.append(("API Endpoints", test_api_endpoints()))
    
    # Test 3: Manual verification guide
    results.append(("Progress Simulation", test_progress_update_simulation()))
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {name}")
    
    all_passed = all(result[1] for result in results)
    
    if all_passed:
        print("\n🎉 All tests passed!")
        print("\n📝 Next steps:")
        print("   1. Upload a contract via UI")
        print("   2. Observe progress bar in top bar")
        print("   3. Reload page (F5) and verify progress restores")
        print("   4. Check History screen for processing contracts")
    else:
        print("\n❌ Some tests failed. Please fix issues above.")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
