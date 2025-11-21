"""
Test Supabase Auth Registration
"""
import requests
import json

# Test data
test_user = {
    "email": "test@example.com",
    "username": "testuser",
    "password": "Test123456"
}

# API endpoint
url = "http://localhost:8000/api/v1/auth/register"

print("🧪 Testing Supabase Auth Registration...")
print(f"📧 Email: {test_user['email']}")
print(f"👤 Username: {test_user['username']}")
print(f"\n📡 Sending request to: {url}")

try:
    response = requests.post(url, json=test_user)
    
    print(f"\n📊 Status Code: {response.status_code}")
    print(f"\n📝 Response:")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    
    if response.status_code == 200:
        print("\n✅ Registration successful!")
    else:
        print(f"\n❌ Registration failed!")
        
except Exception as e:
    print(f"\n❌ Error: {str(e)}")
