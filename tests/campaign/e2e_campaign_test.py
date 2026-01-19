#!/usr/bin/env python3
"""
E2E TEST: Campaign
==================
Tests full campaign workflow: agent + audience + campaign + start + monitor.

Run: python3 tests/campaign/e2e_campaign_test.py
"""

import os
import sys
import time
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../smallest-python-sdk-feat-agent-sdk copy'))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '../../.env'))

from smallestai.atoms import AtomsClient

PHONE_NUMBERS = ["+916366821717", "+919353662554"]

def pp(label, obj):
    print(f"\n{label}:")
    print("-" * 50)
    if isinstance(obj, dict):
        print(json.dumps(obj, indent=2, default=str))
    elif hasattr(obj, 'to_dict'):
        print(json.dumps(obj.to_dict(), indent=2, default=str))
    else:
        print(obj)

def main():
    print("=" * 70)
    print("E2E TEST: CAMPAIGN")
    print("=" * 70)
    print(f"\n📞 Will call: {PHONE_NUMBERS}")
    
    confirm = input("⚠️  Make REAL calls? (y/N): ").strip().lower()
    if confirm != 'y':
        print("Aborted.")
        return
    
    client = AtomsClient()
    agent_id = None
    audience_id = None
    campaign_id = None
    
    try:
        # STEP 1: Get Phone Numbers
        print("\n" + "=" * 60)
        print("STEP 1: GET PHONE NUMBERS")
        print("=" * 60)
        
        phones = client.get_phone_numbers()
        pp("Response", phones)
        
        phone_id = phones["data"][0]["_id"]
        print(f"\n✅ Using: {phones['data'][0]['attributes']['phoneNumber']} (ID: {phone_id})")
        
        # STEP 2: Create Agent
        print("\n" + "=" * 60)
        print("STEP 2: CREATE AGENT (using new_agent)")
        print("=" * 60)
        
        agent_response = client.new_agent(
            name=f"E2E Campaign Agent {int(time.time())}",
            prompt="You are a friendly sales representative. Keep responses short.",
            description="Agent for campaign testing"
        )
        pp("Response", agent_response)
        
        if hasattr(agent_response, 'data'):
            agent_id = agent_response.data if isinstance(agent_response.data, str) else agent_response.data.get('_id')
        
        print(f"\n✅ Agent ID: {agent_id}")
        
        # STEP 3: Create Audience
        print("\n" + "=" * 60)
        print("STEP 3: CREATE AUDIENCE")
        print("=" * 60)
        
        audience = client.create_audience(
            name=f"E2E Audience {int(time.time())}",
            phone_numbers=PHONE_NUMBERS,
            names=[("Test", "User1"), ("Test", "User2")]
        )
        pp("Response", audience)
        
        audience_id = audience["data"]["_id"]
        print(f"\n✅ Audience ID: {audience_id}")
        
        time.sleep(1)
        
        # STEP 4: Create Campaign
        print("\n" + "=" * 60)
        print("STEP 4: CREATE CAMPAIGN (using new_campaign)")
        print("=" * 60)
        
        campaign = client.new_campaign(
            name=f"E2E Campaign {int(time.time())}",
            agent_id=agent_id,
            audience_id=audience_id,
            phone_ids=[phone_id],
            description="E2E test campaign",
            max_retries=1,
            retry_delay=5
        )
        pp("Response", campaign)
        
        if hasattr(campaign, 'data'):
            campaign_id = campaign.data._id if hasattr(campaign.data, '_id') else campaign.data.get('_id')
        
        print(f"\n✅ Campaign ID: {campaign_id}")
        
        # STEP 5: Start Campaign
        print("\n" + "=" * 60)
        print("STEP 5: START CAMPAIGN")
        print("=" * 60)
        
        start = client.start_campaign(id=campaign_id)
        pp("Response", start)
        
        print(f"\n✅ Campaign started!")
        print(f"📞 Calling: {PHONE_NUMBERS}")
        
        # STEP 6: Monitor Campaign
        print("\n" + "=" * 60)
        print("STEP 6: MONITOR CAMPAIGN (3 checks)")
        print("=" * 60)
        
        for i in range(3):
            print(f"\n--- Check {i+1}/3 (waiting 10s) ---")
            time.sleep(10)
            
            status = client.get_campaign_by_id(id=campaign_id)
            campaign_data = status.get("data", {}).get("campaign", {})
            metrics = status.get("data", {}).get("metrics", {})
            
            print(f"Status: {campaign_data.get('status')}")
            print(f"Called: {metrics.get('contacts_called', 0)}/{metrics.get('total_participants', 0)}")
            print(f"Connected: {metrics.get('contacts_connected', 0)}")
        
        # STEP 7: Final Status
        print("\n" + "=" * 60)
        print("STEP 7: FINAL STATUS")
        print("=" * 60)
        
        final = client.get_campaign_by_id(id=campaign_id)
        pp("Response", final)
        
        # SUMMARY
        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(f"  Agent ID:    {agent_id}")
        print(f"  Audience ID: {audience_id}")
        print(f"  Campaign ID: {campaign_id}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        print("\n" + "=" * 60)
        print("CLEANUP")
        print("=" * 60)
        
        cleanup = input("\nDelete? (Y/n): ").strip().lower()
        if cleanup != 'n':
            if campaign_id:
                try:
                    resp = client.delete_campaign(id=campaign_id)
                    pp("Delete Campaign Response", resp if resp else "No response body")
                except Exception as e:
                    print(f"⚠️ Campaign: {e}")
            if audience_id:
                try:
                    resp = client.delete_audience(audience_id)
                    pp("Delete Audience Response", resp)
                except Exception as e:
                    print(f"⚠️ Audience: {e}")
            if agent_id:
                try:
                    resp = client.delete_agent(id=agent_id)
                    pp("Delete Agent Response", resp)
                except Exception as e:
                    print(f"⚠️ Agent: {e}")
        
        print("\n" + "=" * 70)
        print("DONE")
        print("=" * 70)

if __name__ == "__main__":
    main()
