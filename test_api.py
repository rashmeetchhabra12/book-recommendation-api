# test_api.py
import requests
import json

# API endpoint
url = "http://127.0.0.1:5000/recommend"

# Test 1: Valid request with multiple books
print("="*60)
print("Test 1: Valid Request")
print("="*60)

payload1 = {
    "titles": ["The World of Premchand", "Godan", "Aaj ke baad"]
}

try:
    response1 = requests.post(url, json=payload1)
    print(f"Status Code: {response1.status_code}")
    print(f"\nResponse:")
    print(json.dumps(response1.json(), indent=2))
except Exception as e:
    print(f"Error: {e}")

# Test 2: Single book
print("\n" + "="*60)
print("Test 2: Single Book Request")
print("="*60)

payload2 = {
    "titles": ["Harry Potter and the Philosopher's Stone"]
}

try:
    response2 = requests.post(url, json=payload2)
    print(f"Status Code: {response2.status_code}")
    print(f"\nResponse:")
    print(json.dumps(response2.json(), indent=2))
except Exception as e:
    print(f"Error: {e}")

# Test 3: Invalid book (should return 404)
print("\n" + "="*60)
print("Test 3: Invalid Book (Testing Error Handling)")
print("="*60)

payload3 = {
    "titles": ["This Book Does Not Exist 12345"]
}

try:
    response3 = requests.post(url, json=payload3)
    print(f"Status Code: {response3.status_code}")
    print(f"\nResponse:")
    print(json.dumps(response3.json(), indent=2))
except Exception as e:
    print(f"Error: {e}")

# Test 4: Health check
print("\n" + "="*60)
print("Test 4: Health Check Endpoint")
print("="*60)

health_url = "http://127.0.0.1:5000/health"
try:
    response4 = requests.get(health_url)
    print(f"Status Code: {response4.status_code}")
    print(f"\nResponse:")
    print(json.dumps(response4.json(), indent=2))
except Exception as e:
    print(f"Error: {e}")

print("\n" + "="*60)
print("All tests completed!")
print("="*60)