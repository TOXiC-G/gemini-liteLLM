import httpx
import os
import json
from dotenv import load_dotenv

load_dotenv()

API_BASE = "http://localhost:8000/v1"
API_KEY = os.getenv("PROXY_API_KEYS", "").split(",")[0]

def test_client_metadata():
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    # Turn 1: Introducing a new name
    payload1 = {
        "model": "gemini-flash",
        "messages": [
            {"role": "user", "content": "My name is Cosmic Voyager. Remember it!"}
        ]
    }
    
    with httpx.Client(timeout=120.0) as client:
        print("--- Turn 1: Introducing name ---")
        resp1 = client.post(f"{API_BASE}/chat/completions", headers=headers, json=payload1)
        if resp1.status_code != 200:
            print(f"Error Turn 1: {resp1.text}")
            return
        
        data1 = resp1.json()
        print(f"Response: {data1['choices'][0]['message']['content']}")
        
        # Capture the metadata from the response
        captured_metadata = data1.get("chat_metadata")
        print(f"Captured Metadata: {captured_metadata}")
        
        if not captured_metadata:
            print("FAILED: No chat_metadata returned in first response.")
            return

        # Turn 2: Asking for name using the captured metadata
        print("\n--- Turn 2: Asking for name with chat_metadata ---")
        payload2 = {
            "model": "gemini-flash",
            "messages": [
                {"role": "user", "content": "What is my name?"}
            ],
            "chat_metadata": captured_metadata
        }
        
        resp2 = client.post(f"{API_BASE}/chat/completions", headers=headers, json=payload2)
        if resp2.status_code != 200:
            print(f"Error Turn 2: {resp2.text}")
            return
            
        data2 = resp2.json()
        print(f"Response: {data2['choices'][0]['message']['content']}")
        
        if "Cosmic Voyager" in data2['choices'][0]['message']['content']:
            print("\nSUCCESS: Gemini remembered the name using client-provided metadata!")
        else:
            print("\nFAILED: Gemini did not remember the name correctly.")

if __name__ == "__main__":
    test_client_metadata()
