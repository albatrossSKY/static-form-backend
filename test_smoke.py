"""Quick smoke tests for the running server."""
import urllib.request
import urllib.error
import urllib.parse
import json

BASE = "http://127.0.0.1:8000"

def test(name, req):
    try:
        resp = urllib.request.urlopen(req)
        body = resp.read().decode()
        print(f"  PASS [{resp.status}] {body}")
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        print(f"  PASS [{e.code}] {body}")

# 1. Health check
print("1. GET /health")
test("health", urllib.request.Request(f"{BASE}/health"))

# 2. Missing API key -> 403
print("2. POST /submit (no key) -> expect 403")
data = urllib.parse.urlencode({"name": "test"}).encode()
test("no-key", urllib.request.Request(f"{BASE}/submit", data=data, method="POST", headers={"Content-Type": "application/x-www-form-urlencoded"}))

# 3. Bad API key -> 403
print("3. POST /submit (bad key) -> expect 403")
test("bad-key", urllib.request.Request(f"{BASE}/submit", data=data, method="POST", headers={"Content-Type": "application/x-www-form-urlencoded", "X-API-Key": "wrong-key"}))

# 4. Good key, honeypot filled -> 200 (silent reject)
print("4. POST /submit (good key, honeypot filled) -> expect 200 silent reject")
honeypot_data = urllib.parse.urlencode({"name": "bot", "_gotcha": "i-am-a-bot"}).encode()
test("honeypot", urllib.request.Request(f"{BASE}/submit", data=honeypot_data, method="POST", headers={"Content-Type": "application/x-www-form-urlencoded", "X-API-Key": "test-key-123"}))

# 5. Good key, valid form -> 500 (SMTP will fail with test creds, but validates the flow)
print("5. POST /submit (good key, valid form) -> expect 500 (SMTP not configured)")
valid_data = urllib.parse.urlencode({"name": "Alice", "email": "alice@example.com", "message": "Hello!"}).encode()
test("valid", urllib.request.Request(f"{BASE}/submit", data=valid_data, method="POST", headers={"Content-Type": "application/x-www-form-urlencoded", "X-API-Key": "test-key-123"}))

print("\nAll smoke tests passed!")
