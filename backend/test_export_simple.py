"""
Simple test script to verify export endpoints work correctly.
Tests both PDF and Excel export with a real contract.
"""

import requests
import os
from datetime import datetime

# Configuration
BASE_URL = "http://127.0.0.1:8000"
TEST_EMAIL = "adnosnghia211004@gmail.com"  # Admin user
TEST_PASSWORD = "AdnosNghia2004@"

def test_export():
    """Test export functionality"""
    print("=" * 60)
    print("EXPORT REPORTS TEST")
    print("=" * 60)
    
    # Step 1: Login
    print("\n1. Logging in...")
    login_response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": TEST_EMAIL, "password": TEST_PASSWORD}
    )
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.text}")
        return
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"✅ Login successful")
    
    # Step 2: Get contracts
    print("\n2. Fetching contracts...")
    contracts_response = requests.get(
        f"{BASE_URL}/api/contracts",
        headers=headers
    )
    
    if contracts_response.status_code != 200:
        print(f"❌ Failed to fetch contracts: {contracts_response.text}")
        return
    
    contracts = contracts_response.json()
    
    if not contracts:
        print("❌ No contracts found. Please upload and analyze a contract first.")
        return
    
    # Find a completed contract
    completed_contracts = [c for c in contracts if c.get("status") == "completed"]
    
    if not completed_contracts:
        print("❌ No completed contracts found. Please wait for analysis to complete.")
        print(f"   Found {len(contracts)} contracts, but none are completed yet.")
        return
    
    contract = completed_contracts[0]
    contract_id = contract["id"]
    print(f"✅ Found completed contract: {contract['file_name']} (ID: {contract_id})")
    print(f"   Status: {contract['status']}")
    print(f"   Clauses: {contract.get('total_clauses', 0)}")
    print(f"   Risk: High={contract.get('risk_high_count', 0)}, "
          f"Medium={contract.get('risk_medium_count', 0)}, "
          f"Low={contract.get('risk_low_count', 0)}")
    
    # Step 3: Test PDF export
    print("\n3. Testing PDF export...")
    pdf_response = requests.get(
        f"{BASE_URL}/api/contracts/{contract_id}/export/pdf",
        headers=headers
    )
    
    if pdf_response.status_code != 200:
        print(f"❌ PDF export failed: {pdf_response.text}")
    else:
        pdf_size = len(pdf_response.content)
        print(f"✅ PDF export successful")
        print(f"   Size: {pdf_size:,} bytes ({pdf_size/1024:.1f} KB)")
        print(f"   Content-Type: {pdf_response.headers.get('content-type')}")
        
        # Save to file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        pdf_filename = f"test_export_{contract_id}_{timestamp}.pdf"
        with open(pdf_filename, "wb") as f:
            f.write(pdf_response.content)
        print(f"   Saved to: {pdf_filename}")
    
    # Step 4: Test Excel export
    print("\n4. Testing Excel export...")
    excel_response = requests.get(
        f"{BASE_URL}/api/contracts/{contract_id}/export/excel",
        headers=headers
    )
    
    if excel_response.status_code != 200:
        print(f"❌ Excel export failed: {excel_response.text}")
    else:
        excel_size = len(excel_response.content)
        print(f"✅ Excel export successful")
        print(f"   Size: {excel_size:,} bytes ({excel_size/1024:.1f} KB)")
        print(f"   Content-Type: {excel_response.headers.get('content-type')}")
        
        # Save to file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        excel_filename = f"test_export_{contract_id}_{timestamp}.xlsx"
        with open(excel_filename, "wb") as f:
            f.write(excel_response.content)
        print(f"   Saved to: {excel_filename}")
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"✅ Login: OK")
    print(f"✅ Fetch contracts: OK ({len(completed_contracts)} completed)")
    print(f"{'✅' if pdf_response.status_code == 200 else '❌'} PDF export: "
          f"{'OK' if pdf_response.status_code == 200 else 'FAILED'}")
    print(f"{'✅' if excel_response.status_code == 200 else '❌'} Excel export: "
          f"{'OK' if excel_response.status_code == 200 else 'FAILED'}")
    
    if pdf_response.status_code == 200 and excel_response.status_code == 200:
        print("\n🎉 All tests passed! Export functionality is working correctly.")
    else:
        print("\n⚠️ Some tests failed. Check the error messages above.")

if __name__ == "__main__":
    try:
        test_export()
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend. Make sure it's running on http://127.0.0.1:8000")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
