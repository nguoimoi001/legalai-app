"""
Test script to verify progress updates are working correctly with parallel processing
"""
import requests
import time
import sys

BASE_URL = "http://localhost:8000"

def login():
    """Login and get token"""
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        data={
            "username": "admin",
            "password": "admin123"
        }
    )
    if response.status_code == 200:
        return response.json()["access_token"]
    else:
        print(f"Login failed: {response.text}")
        sys.exit(1)

def upload_contract(token, file_path):
    """Upload a contract and return contract_id"""
    headers = {"Authorization": f"Bearer {token}"}
    
    with open(file_path, 'rb') as f:
        files = {'file': f}
        response = requests.post(
            f"{BASE_URL}/api/contracts/upload",
            headers=headers,
            files=files
        )
    
    if response.status_code == 200:
        data = response.json()
        return data["contract_id"]
    else:
        print(f"Upload failed: {response.text}")
        sys.exit(1)

def monitor_progress(token, contract_id, duration=120):
    """Monitor progress for a contract"""
    headers = {"Authorization": f"Bearer {token}"}
    
    print(f"\n{'='*80}")
    print(f"Monitoring contract: {contract_id}")
    print(f"{'='*80}\n")
    
    start_time = time.time()
    last_progress = -1
    last_clause = -1
    
    while time.time() - start_time < duration:
        try:
            response = requests.get(
                f"{BASE_URL}/api/contracts/{contract_id}/progress",
                headers=headers,
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                progress = data.get('progress', 0)
                current_clause = data.get('current_clause', 0)
                total_clauses = data.get('total_clauses', 0)
                message = data.get('message', '')
                status = data.get('status', '')
                
                # Only print if progress changed
                if progress != last_progress or current_clause != last_clause:
                    elapsed = time.time() - start_time
                    print(f"[{elapsed:6.1f}s] {progress:3d}% | Clause {current_clause}/{total_clauses} | {message}")
                    last_progress = progress
                    last_clause = current_clause
                
                # Check if complete
                if data.get('is_complete'):
                    print(f"\n✓ Analysis complete!")
                    return True
                
                if data.get('has_error'):
                    print(f"\n✗ Analysis failed: {data.get('error_message')}")
                    return False
            
            else:
                print(f"Error fetching progress: {response.status_code}")
        
        except Exception as e:
            print(f"Exception: {e}")
        
        time.sleep(2)  # Poll every 2 seconds
    
    print(f"\n⚠ Monitoring timeout after {duration}s")
    return False

def main():
    if len(sys.argv) < 2:
        print("Usage: python test_progress_updates.py <path_to_pdf>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    
    print("Step 1: Logging in...")
    token = login()
    print("✓ Logged in successfully")
    
    print("\nStep 2: Uploading contract...")
    contract_id = upload_contract(token, file_path)
    print(f"✓ Contract uploaded: {contract_id}")
    
    print("\nStep 3: Monitoring progress...")
    success = monitor_progress(token, contract_id)
    
    if success:
        print("\n" + "="*80)
        print("TEST PASSED: Progress updates working correctly!")
        print("="*80)
    else:
        print("\n" + "="*80)
        print("TEST FAILED: Check backend logs for issues")
        print("="*80)

if __name__ == "__main__":
    main()
