"""
FULL CAMPAIGN LIFECYCLE TEST (SDK)
==================================
Run cell-by-cell to test the complete campaign workflow using SDK.

Requirements:
- SMALLEST_API_KEY in .env
- Phone number rented and linked to agent in Dashboard
"""

import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../smallest-python-sdk-feat-agent-sdk copy'))

from dotenv import load_dotenv
load_dotenv()

from smallestai.atoms import AtomsClient
from smallestai.atoms.models.create_agent_request import CreateAgentRequest

client = AtomsClient()

print("Setup complete!")

# %% Cell 1: List available phone numbers (need REST for this - SDK doesn't have method)
print("\n=== CELL 1: List Phone Numbers ===")

import requests
API_KEY = os.getenv("SMALLEST_API_KEY")
resp = requests.get(
    "https://atoms.smallest.ai/api/v1/product/phone-numbers",
    headers={"Authorization": f"Bearer {API_KEY}"}
)
phones = resp.json().get("data", [])

print(f"Found {len(phones)} phone(s):")
for p in phones:
    print(f"  {p['attributes']['phoneNumber']} -> ID: {p['_id']}, Agent: {p.get('agentId', 'NONE')}")

# Pick a phone ID to use
if phones:
    PHONE_PRODUCT_ID = phones[0]["_id"]
    print(f"\nUsing: {phones[0]['attributes']['phoneNumber']}")

# %% Cell 2: Create agent with telephonyProductId (SDK)
print("\n=== CELL 2: Create Agent with Phone (SDK) ===")

try:
    agent_response = client.create_agent(
        create_agent_request=CreateAgentRequest(
            name=f"Campaign Test Agent {int(time.time())}",
            telephony_product_id=PHONE_PRODUCT_ID
        )
    )
    print(f"Response: {agent_response}")
    
    # Extract agent ID
    if hasattr(agent_response, 'data'):
        AGENT_ID = agent_response.data if isinstance(agent_response.data, str) else agent_response.data.get('_id')
    else:
        AGENT_ID = str(agent_response)
    print(f"Created agent: {AGENT_ID}")
    
except Exception as e:
    print(f"Error: {e}")
    AGENT_ID = None

# %% Cell 3: Verify phone is linked (REST check)
print("\n=== CELL 3: Verify Phone Linked ===")

if AGENT_ID:
    resp = requests.get(
        f"https://atoms.smallest.ai/api/v1/agent/{AGENT_ID}",
        headers={"Authorization": f"Bearer {API_KEY}"}
    )
    agent_data = resp.json().get("data", {})
    
    print(f"Agent Name: {agent_data.get('name')}")
    print(f"Agent phoneNumber: {agent_data.get('phoneNumber', 'NOT SET')}")

# %% Cell 4: Set audience ID
print("\n=== CELL 4: Set Audience ID ===")

AUDIENCE_ID = "69635b990eb97108465cd428"  # Your audience from Dashboard
print(f"Using audience: {AUDIENCE_ID}")

# %% Cell 5: Create campaign (SDK)
print("\n=== CELL 5: Create Campaign (SDK) ===")

CAMPAIGN_ID = None

if AGENT_ID:
    try:
        campaign = client.create_campaign(
            campaign_post_request={
                "name": f"Lifecycle Test {int(time.time())}",
                "description": "SDK lifecycle test",
                "agentId": AGENT_ID,
                "audienceId": AUDIENCE_ID
            }
        )
        
        print(f"Response: {campaign}")
        print(f"Data type: {type(campaign.data)}")
        print(f"Data: {campaign.data}")
        
        # Extract campaign ID
        if isinstance(campaign.data, dict):
            CAMPAIGN_ID = campaign.data.get('_id')
        else:
            CAMPAIGN_ID = getattr(campaign.data, '_id', None) or getattr(campaign.data, 'id', None)
        
        print(f"\nCampaign ID: {CAMPAIGN_ID}")
        
    except Exception as e:
        print(f"Error: {e}")

# %% Cell 6: Start campaign (SDK)
print("\n=== CELL 6: Start Campaign (SDK) ===")

if CAMPAIGN_ID:
    try:
        result = client.start_campaign(id=CAMPAIGN_ID)
        print(f"Start result: {result}")
        print("Campaign started!")
    except Exception as e:
        print(f"Error: {e}")

# %% Cell 7: Check campaign status (REST - SDK has parsing issues)
print("\n=== CELL 7: Check Campaign Status ===")

if CAMPAIGN_ID:
    time.sleep(3)
    
    resp = requests.get(
        f"https://atoms.smallest.ai/api/v1/campaign/{CAMPAIGN_ID}",
        headers={"Authorization": f"Bearer {API_KEY}"}
    )
    data = resp.json().get("data", {})
    
    campaign = data.get("campaign", {})
    metrics = data.get("metrics", {})
    
    print(f"Status: {campaign.get('status')}")
    print(f"Error: {campaign.get('error', 'None')}")
    print(f"Total: {metrics.get('total_participants')}")
    print(f"Called: {metrics.get('contacts_called')}")

# %% Cell 8: Pause campaign (SDK)
print("\n=== CELL 8: Pause Campaign (SDK) ===")

if CAMPAIGN_ID:
    try:
        client.pause_campaign(id=CAMPAIGN_ID)
        print("Campaign paused!")
    except Exception as e:
        print(f"Pause error: {e}")

# %% Cell 9: Delete campaign (SDK)
print("\n=== CELL 9: Delete Campaign (SDK) ===")

if CAMPAIGN_ID:
    try:
        client.delete_campaign(id=CAMPAIGN_ID)
        print("Campaign deleted!")
    except Exception as e:
        print(f"Delete error: {e}")

# %% Cell 10: Delete test agent (SDK)
print("\n=== CELL 10: Delete Test Agent (SDK) ===")

if AGENT_ID:
    try:
        client.delete_agent(id=AGENT_ID)
        print("Agent deleted!")
    except Exception as e:
        print(f"Delete agent error: {e}")

print("\n=== TEST COMPLETE ===")
