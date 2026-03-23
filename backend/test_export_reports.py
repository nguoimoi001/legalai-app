"""
Test script for PDF and Excel export functionality.

Usage:
    python test_export_reports.py
"""

import requests
import json
from pathlib import Path

# Configuration
BASE_URL = "http://localhost:8000"
TEST_EMAIL = "admin@legalai.com"
TEST_PASSWORD = "AdnosNghia2004@"

def login():
    """Login and get access token."""
    print("\n🔐 Logging in...")
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": TEST_EMAIL, "password": TEST_PASSWORD}
    )
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        print(f"✅ Login successful")
        return token
    else:
        print(f"❌ Login failed: {response.status_code}")
        print(response.text)
        return None


def get_completed_contracts(token):
    """Get list of completed contracts."""
    print("\n📋 Fetching completed contracts...")
    response = requests.get(
        f"{BASE_URL}/api/contracts",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    if response.status_code == 200:
        contracts = response.json()
        completed = [c for c in contracts if c["status"] == "completed"]
        print(f"✅ Found {len(completed)} completed contracts")
        return completed
    else:
        print(f"❌ Failed to fetch contracts: {response.status_code}")
        return []


def export_pdf(contract_id, token, output_dir="exports"):
    """Export contract as PDF."""
    print(f"\n📄 Exporting PDF for contract {contract_id}...")
    
    response = requests.get(
        f"{BASE_URL}/api/contracts/{contract_id}/export/pdf",
        headers={"Authorization": f"Bearer {token}"},
        stream=True
    )
    
    if response.status_code == 200:
        # Create output directory
        Path(output_dir).mkdir(exist_ok=True)
        
        # Get filename from Content-Disposition header
        content_disp = response.headers.get("Content-Disposition", "")
        if "filename=" in content_disp:
            filename = content_disp.split("filename=")[1].strip()
        else:
            filename = f"contract_{contract_id}.pdf"
        
        # Save file
        filepath = Path(output_dir) / filename
        with open(filepath, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        file_size = filepath.stat().st_size
        print(f"✅ PDF exported successfully")
        print(f"   File: {filepath}")
        print(f"   Size: {file_size:,} bytes ({file_size/1024:.1f} KB)")
        return True
    else:
        print(f"❌ PDF export failed: {response.status_code}")
        print(response.text)
        return False


def export_excel(contract_id, token, output_dir="exports"):
    """Export contract as Excel."""
    print(f"\n📊 Exporting Excel for contract {contract_id}...")
    
    response = requests.get(
        f"{BASE_URL}/api/contracts/{contract_id}/export/excel",
        headers={"Authorization": f"Bearer {token}"},
        stream=True
    )
    
    if response.status_code == 200:
        # Create output directory
        Path(output_dir).mkdir(exist_ok=True)
        
        # Get filename from Content-Disposition header
        content_disp = response.headers.get("Content-Disposition", "")
        if "filename=" in content_disp:
            filename = content_disp.split("filename=")[1].strip()
        else:
            filename = f"contract_{contract_id}.xlsx"
        
        # Save file
        filepath = Path(output_dir) / filename
        with open(filepath, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        file_size = filepath.stat().st_size
        print(f"✅ Excel exported successfully")
        print(f"   File: {filepath}")
        print(f"   Size: {file_size:,} bytes ({file_size/1024:.1f} KB)")
        return True
    else:
        print(f"❌ Excel export failed: {response.status_code}")
        print(response.text)
        return False


def main():
    """Main test function."""
    print("="*60)
    print("🧪 TESTING EXPORT FUNCTIONALITY")
    print("="*60)
    
    # Login
    token = login()
    if not token:
        print("\n❌ Cannot proceed without authentication")
        return
    
    # Get completed contracts
    contracts = get_completed_contracts(token)
    if not contracts:
        print("\n⚠️  No completed contracts found")
        print("   Please upload and analyze a contract first")
        return
    
    # Test export with first completed contract
    contract = contracts[0]
    contract_id = contract["id"]
    contract_name = contract["file_name"]
    
    print(f"\n📝 Testing with contract:")
    print(f"   ID: {contract_id}")
    print(f"   Name: {contract_name}")
    print(f"   Clauses: {contract['total_clauses']}")
    print(f"   Risk: High={contract['risk_high_count']}, "
          f"Medium={contract['risk_medium_count']}, "
          f"Low={contract['risk_low_count']}")
    
    # Export PDF
    pdf_success = export_pdf(contract_id, token)
    
    # Export Excel
    excel_success = export_excel(contract_id, token)
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    print(f"PDF Export:   {'✅ PASS' if pdf_success else '❌ FAIL'}")
    print(f"Excel Export: {'✅ PASS' if excel_success else '❌ FAIL'}")
    
    if pdf_success and excel_success:
        print("\n🎉 All tests passed!")
        print(f"   Check the 'exports/' directory for generated files")
    else:
        print("\n⚠️  Some tests failed")
    
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
