#!/usr/bin/env python3
"""
PROBE: Post-Call Analytics API
==============================
Tests what fields exist and how to configure postCallAnalyticsConfig.

Run: python3 tests/analytics/probe_postcall_api.py
"""

import os
import sys
import json
import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../smallest-python-sdk-feat-agent-sdk copy'))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '../../.env'))

API_KEY = os.environ.get("SMALLEST_API_KEY")
BASE_URL = "https://atoms.smallest.ai/api/v1"

def pp(label, obj):
    print(f"\n{label}:")
    print("-" * 50)
    if isinstance(obj, dict):
        print(json.dumps(obj, indent=2, default=str))
    else:
        print(obj)

def main():
    print("=" * 70)
    print("PROBE: POST-CALL ANALYTICS API")
    print("=" * 70)
    
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    
    # 1. Get an existing agent to see postCallAnalyticsConfig structure
    print("\n" + "=" * 60)
    print("STEP 1: GET AGENT WITH postCallAnalyticsConfig")
    print("=" * 60)
    
    agents_resp = requests.get(f"{BASE_URL}/agent", headers=headers)
    agents = agents_resp.json()
    
    if agents.get("data", {}).get("agents"):
        agent = agents["data"]["agents"][0]
        agent_id = agent["_id"]
        print(f"Agent: {agent.get('name')} ({agent_id})")
        
        # Check if postCallAnalyticsConfig exists
        if "postCallAnalyticsConfig" in agent:
            pp("postCallAnalyticsConfig", agent["postCallAnalyticsConfig"])
        else:
            print("No postCallAnalyticsConfig on agent list response")
        
        # Get full agent details
        agent_detail_resp = requests.get(f"{BASE_URL}/agent/{agent_id}", headers=headers)
        agent_detail = agent_detail_resp.json()
        
        if agent_detail.get("data"):
            data = agent_detail["data"]
            print(f"\nFull agent keys: {list(data.keys())}")
            if "postCallAnalyticsConfig" in data:
                pp("postCallAnalyticsConfig (from detail)", data["postCallAnalyticsConfig"])
            else:
                print("No postCallAnalyticsConfig in agent detail response")
    
    # 2. Try to PATCH agent with postCallAnalyticsConfig
    print("\n" + "=" * 60)
    print("STEP 2: TRY PATCH WITH postCallAnalyticsConfig")
    print("=" * 60)
    
    # Create a test agent first
    create_resp = requests.post(
        f"{BASE_URL}/agent",
        headers=headers,
        json={"name": "PostCall Test Agent"}
    )
    pp("Create Agent", create_resp.json())
    test_agent_id = create_resp.json().get("data")
    
    if test_agent_id:
        # Try to patch with postCallAnalyticsConfig
        patch_data = {
            "postCallAnalyticsConfig": {
                "successMetrics": [
                    {"identifier": "sale_made", "description": "Customer made a purchase"},
                    {"identifier": "meeting_booked", "description": "Meeting was scheduled"}
                ],
                "dispositionMetrics": [
                    {"identifier": "interested", "type": "boolean", "description": "Was customer interested?"},
                    {"identifier": "follow_up", "type": "text", "description": "Follow up notes"}
                ]
            }
        }
        
        print(f"Attempting PATCH /agent/{test_agent_id} with:")
        pp("Payload", patch_data)
        
        patch_resp = requests.patch(
            f"{BASE_URL}/agent/{test_agent_id}",
            headers=headers,
            json=patch_data
        )
        
        print(f"\nStatus: {patch_resp.status_code}")
        pp("Response", patch_resp.json() if patch_resp.status_code < 400 else patch_resp.text)
        
        # Verify by fetching agent again
        verify_resp = requests.get(f"{BASE_URL}/agent/{test_agent_id}", headers=headers)
        if verify_resp.status_code == 200:
            verify_data = verify_resp.json().get("data", {})
            if "postCallAnalyticsConfig" in verify_data:
                pp("postCallAnalyticsConfig (after PATCH)", verify_data["postCallAnalyticsConfig"])
            else:
                print("postCallAnalyticsConfig NOT present after PATCH")
        
        # Cleanup
        print("\n" + "=" * 60)
        print("CLEANUP")
        print("=" * 60)
        del_resp = requests.delete(f"{BASE_URL}/agent/{test_agent_id}", headers=headers)
        print(f"Delete agent: {del_resp.status_code}")
    
    # 3. Check a completed call for postCallAnalytics
    print("\n" + "=" * 60)
    print("STEP 3: CHECK CALL FOR postCallAnalytics")
    print("=" * 60)
    
    calls_resp = requests.get(f"{BASE_URL}/conversation?limit=5&statusFilter=completed", headers=headers)
    calls = calls_resp.json()
    
    if calls.get("data", {}).get("logs"):
        call = calls["data"]["logs"][0]
        call_id = call.get("callId")
        print(f"Call: {call_id}")
        
        # Check fields in list response
        for key in ["postCallAnalytics", "dispositionMetrics", "agentDispositionConfig"]:
            if key in call:
                pp(f"{key} (in list)", call[key])
            else:
                print(f"{key}: not in list response")
        
        # Get full call details
        call_detail_resp = requests.get(f"{BASE_URL}/conversation/{call_id}", headers=headers)
        if call_detail_resp.status_code == 200:
            call_detail = call_detail_resp.json().get("data", {})
            print(f"\nFull call keys: {list(call_detail.keys())}")
            
            for key in ["postCallAnalytics", "dispositionMetrics", "agentDispositionConfig"]:
                if key in call_detail:
                    pp(f"{key} (in detail)", call_detail[key])
    
    print("\n" + "=" * 70)
    print("DONE")
    print("=" * 70)

if __name__ == "__main__":
    main()
