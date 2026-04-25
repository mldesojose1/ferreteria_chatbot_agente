import httpx
import json

url = "http://127.0.0.1:8080/api/v1/chat/session"
payload = {"clientName": "Juan", "channel": "web"}
headers = {"Content-Type": "application/json"}

try:
    with httpx.Client(timeout=60.0) as client:
        response = client.post(url, json=payload, headers=headers)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            session_id = response.json().get("sessionId")
            print(f"Session Created: {session_id}")
            
            # Now send message
            msg_url = "http://127.0.0.1:8080/api/v1/chat/message"
            msg_payload = {
                "sessionId": session_id,
                "message": "Quiero materiales para hacer un baño de 2x2"
            }
            msg_response = client.post(msg_url, json=msg_payload)
            print(f"Message Status: {msg_response.status_code}")
            print(f"Message Response: {msg_response.text}")
except Exception as e:
    print(f"Error: {e}")
