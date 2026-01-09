"""
Make a real outbound call
"""

import os
from dotenv import load_dotenv
load_dotenv()

import requests

api_key = os.getenv("SMALLEST_API_KEY")
if not api_key:
    print("ERROR: SMALLEST_API_KEY not found")
    exit(1)

print("=" * 50)
print("Making Real Outbound Call")
print("=" * 50)

base_url = "https://atoms.smallest.ai/api/v1"
headers = {"Authorization": f"Bearer {api_key}"}

print("\n1. Getting agents...")
response = requests.get(f"{base_url}/agent", headers=headers)
agents = response.json()

# Extract agents list from response
agents_list = agents.get('data', {}).get('agents', [])
if not agents_list:
    print("   No agents found!")
    exit(1)

agent = agents_list[0]
agent_id = agent['_id']
print(f"   Found: {agent['name']} ({agent_id})")

print("\n2. Making call to +916366821717...")
call_response = requests.post(
    f"{base_url}/conversation/outbound",
    headers=headers,
    json={
        "agentId": agent_id,
        "phoneNumber": "+916366821717"
    }
)

print(f"\n   Status: {call_response.status_code}")
result = call_response.json()
print(f"   Response: {result}")

if result.get('status') == True:
    print("\n   ✅ Call initiated! Your phone should ring soon.")
    if result.get('data'):
        print(f"   Call ID: {result['data'].get('callId', 'N/A')}")
else:
    print(f"\n   ❌ Failed: {result.get('errors', result)}")
