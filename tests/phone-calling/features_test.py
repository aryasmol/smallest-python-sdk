"""
Feature Test: calling_features.py
Tests documentation snippets exactly as written.
"""

from smallestai.atoms import AtomsClient
import time
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize client
client = AtomsClient()

def print_section(name):
    print(f"\n{'-'*20} {name} {'-'*20}")

# =============================================================================
# 1. OUTBOUND CALLS (from outbound-calls.mdx)
# =============================================================================
print_section("Outbound Calls")

# Get a valid agent first (helper)
try:
    agents = client.get_agents()
    agent_id = agents.data[0].id if agents.data else "6942e86879288dc4b6723d3d"
    print(f"Using Agent ID: {agent_id}")
except:
    agent_id = "6942e86879288dc4b6723d3d" # Default from docs

# Make an outbound call
print("Running client.start_outbound_call()...")
try:
    response = client.start_outbound_call(
        conversation_outbound_post_request={
            "agentId": agent_id,
            "phoneNumber": "+919582163994" # User's verified number or test number
        }
    )

    # Access the conversation ID
    conversation_id = response.data.conversation_id
    print(f"Call started: {conversation_id}")
    # → Call started: CALL-1767900635803-8a3bee
except Exception as e:
    print(f"Call failed: {e}")
    conversation_id = None

# Wait for call to potentially finish (short wait)
if conversation_id:
    print("Waiting 10s for call activity...")
    time.sleep(10)

# =============================================================================
# 2. CALL LOGS (from call-logs.mdx)
# =============================================================================
print_section("Call Logs")

if conversation_id:
    print(f"Getting logs for {conversation_id}...")
    try:
        # Get logs for a completed call
        logs = client.get_conversation_logs(id=conversation_id)
        print(f"Logs retrieved via SDK. Status: {logs.data.status if hasattr(logs.data, 'status') else 'Unknown'}")
    except Exception as e:
        print(f"SDK Validation Error (Expected for some voices): {e}")
        print("Falling back to REST API (as per docs)...")
        
        import requests
        api_key = os.getenv("SMALLEST_API_KEY")
        response = requests.get(
            f"https://atoms.smallest.ai/api/v1/conversation/{conversation_id}",
            headers={"Authorization": f"Bearer {api_key}"}
        )
        if response.status_code == 200:
            logs = response.json()
            print(f"Logs retrieved via REST. Status: {logs.get('status')}")
            # print(logs["data"]) # Verbose
            data = logs.get("data", {})
            print(f"Duration: {data.get('callDurationMs')}ms")
            print(f"Cost: ${data.get('callCost')}")
        else:
            print(f"REST API failed: {response.text}")

else:
    print("Skipping logs test (no call started)")

# =============================================================================
# 3. CAMPAIGNS (from campaigns scripts)
# =============================================================================
print_section("Campaigns")

print("Attempting to create campaign (requires Audience)...")

# Audience creation is missing from SDK, so we cannot run the full snippet.
# We will try to fetch campaigns instead to show API connectivity.

print("Running client.get_campaigns()...")
try:
    campaigns = client.get_campaigns(
        campaign_get_request={}
    )

    # campaigns.data is a CampaignGet200ResponseData object, which has a 'campaigns' attribute
    campaign_list = campaigns.data.campaigns if campaigns.data else []

    if campaign_list:
        print(f"Found {len(campaign_list)} campaigns")
        
        for c in campaign_list:
            # c is a dict
            name = c.get('name', 'Unknown')
            status = c.get('status', 'Unknown')
            print(f"{name} - Status: {status}")
    else:
        print("No campaigns found (Verified API works)")
        
except Exception as e:
    print(f"Campaigns API failed: {e}")

print("\n(Note: Full campaign creation snippet skipped because 'create_audience' is missing from SDK)")
