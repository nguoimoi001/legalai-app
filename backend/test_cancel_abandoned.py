#!/usr/bin/env python3
"""
Test cancel-abandoned endpoint
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_cancel_abandoned():
    print("\n" + "="*60)
    print("🧪 Test: Cancel Abandoned Contracts")
    print("="*60)
    
    # Call endpoint
    print("\n📡 Calling POST /api/contracts/cancel-abandoned...")
    response = requests.post(f"{BASE_URL}/api/contracts/cancel-abandoned")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success!")
        print(f"   Failed count: {data.get('failed_count', 0)}")
        print(f"   Message: {data.get('message', '')}")
    else:
        print(f"❌ Error: {response.status_code}")
        print(f"   {response.text}")
    
    print("="*60 + "\n")

if __name__ == "__main__":
    test_cancel_abandoned()
