import requests
import json

BASE_URL = "http://127.0.0.1:5001"

def test_length(setting):
    print(f"\nTesting setting: {setting}")
    data = {
        "target": "https://secure-login-bank.xyz/verify",
        "settings": {
            "ai_length": setting,
            "ai_style": "professional"
        }
    }
    try:
        resp = requests.post(f"{BASE_URL}/api/scan", json=data)
        result = resp.json()
        analysis = result.get('ai_analysis', '')
        length = len(analysis)
        print(f"Result Length: {length} chars")
        print(f"Analysis Preview: {analysis[:100]}...")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    # Note: app.py must be running for this to work.
    # We'll just run representative tests.
    for s in ['short', 'medium', 'long']:
        test_length(s)
