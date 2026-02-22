import httpx
import json
import os
from dotenv import load_dotenv

load_dotenv()

API_BASE = "http://localhost:8000/v1"
API_KEY = os.getenv("PROXY_API_KEYS", "your-secret-key").split(",")[0]

def test_multiturn():
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    # Turn 1: Introduce name
    print("--- Turn 1: Introducing name ---")
    payload1 = {
        "model": "gemini-flash",
        "messages": [
            {"role": "user", "content": "Hi, for this chat my name is Antigravity."}
        ]
    }
    
    with httpx.Client(timeout=120.0) as client:
        print("Sending Turn 1...")
        resp1 = client.post(f"{API_BASE}/chat/completions", headers=headers, json=payload1)
        print(f"Turn 1 status: {resp1.status_code}")
        if resp1.status_code != 200:
            print(f"Error Turn 1: {resp1.text}")
            return
            
        data1 = resp1.json()
        chat_id = data1.get("chat_id")
        content1 = data1["choices"][0]["message"]["content"]
        print(f"Response: {content1}")
        print(f"Captured Chat ID: {chat_id}")

        if not chat_id:
            print("FAILED: No chat_id returned in first response.")
            return

        # Turn 2: Ask for name using chat_id
        print("\n--- Turn 2: Asking for name with chat_id ---")
        payload2 = {
            "model": "gemini-flash",
            "chat_id": chat_id,
            "messages": [
                {"role": "user", "content": "What is my name?"}
            ]
        }
        
        resp2 = client.post(f"{API_BASE}/chat/completions", headers=headers, json=payload2)
        if resp2.status_code != 200:
            print(f"Error Turn 2: {resp2.text}")
            return
            
        data2 = resp2.json()
        content2 = data2["choices"][0]["message"]["content"]
        print(f"Response: {content2}")
        
        if "Antigravity" in content2:
            print("\nSUCCESS: Gemini remembered the name!")
        else:
            print("\nFAILED: Gemini did not remember the name.")
            print(f"Debug: Full response text: {content2}")

if __name__ == "__main__":
    test_multiturn()
