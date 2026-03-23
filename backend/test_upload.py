"""Test upload endpoint"""
import requests

# Test with a simple text file
files = {'file': ('test.txt', b'Dieu 1: Test content', 'text/plain')}
headers = {'Authorization': 'Bearer YOUR_TOKEN_HERE'}

response = requests.post('http://127.0.0.1:8000/api/contracts/upload', files=files, headers=headers)
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
