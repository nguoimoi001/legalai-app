"""
Test Groq API connection
Kiểm tra xem API key có hoạt động không
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

print("="*60)
print("GROQ API CONNECTION TEST")
print("="*60)

# Check API key
if not GROQ_API_KEY:
    print("❌ GROQ_API_KEY not found in .env file")
    exit(1)

print(f"✅ API Key found: {GROQ_API_KEY[:10]}...{GROQ_API_KEY[-4:]}")
print(f"   Length: {len(GROQ_API_KEY)} characters")

# Test 1: List models
print("\n[Test 1] Checking API key validity...")
try:
    response = requests.get(
        "https://api.groq.com/openai/v1/models",
        headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
        timeout=10
    )
    
    if response.status_code == 200:
        print("✅ API key is VALID")
        models = response.json()
        print(f"   Available models: {len(models.get('data', []))}")
    elif response.status_code == 401:
        print("❌ API key is INVALID (401 Unauthorized)")
        print(f"   Response: {response.text[:200]}")
    else:
        print(f"⚠️  Unexpected status: {response.status_code}")
        print(f"   Response: {response.text[:200]}")
except Exception as e:
    print(f"❌ Connection error: {e}")
    exit(1)

# Test 2: Simple chat completion
print("\n[Test 2] Testing chat completion...")
try:
    payload = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {"role": "user", "content": "Say 'Hello' in Vietnamese"}
        ],
        "temperature": 0.1,
        "max_tokens": 50
    }
    
    response = requests.post(
        GROQ_API_URL,
        headers={
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        },
        json=payload,
        timeout=30
    )
    
    if response.status_code == 200:
        result = response.json()
        content = result["choices"][0]["message"]["content"]
        print(f"✅ Chat completion works!")
        print(f"   Response: {content}")
    else:
        print(f"❌ Chat completion failed: {response.status_code}")
        print(f"   Response: {response.text[:300]}")
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "="*60)
print("TEST COMPLETED")
print("="*60)

# Recommendations
print("\n📋 RECOMMENDATIONS:")
if response.status_code == 200:
    print("✅ Groq API is working! You can enable it:")
    print("   1. Set USE_CLOUD_LLM=true in backend/.env")
    print("   2. Restart backend server")
    print("   3. Enjoy 90% faster processing!")
else:
    print("❌ Groq API not working. Options:")
    print("   1. Check your API key at: https://console.groq.com")
    print("   2. Copy the FULL key (should start with 'gsk_')")
    print("   3. Update GROQ_API_KEY in backend/.env")
    print("   4. Or use Ollama local (slower but works offline)")
