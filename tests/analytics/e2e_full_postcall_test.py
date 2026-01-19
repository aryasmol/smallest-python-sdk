#!/usr/bin/env python3
"""
E2E TEST: Full Post-Call Analytics Flow
========================================
Tests disposition metrics extraction after a real call.

⚠️ WARNING: This test makes REAL calls and will cost credits.

Run: python3 tests/analytics/e2e_full_postcall_test.py
"""

import os
import sys
import json
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../smallest-python-sdk-feat-agent-sdk copy'))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '../../.env'))

from smallestai.atoms import AtomsClient

# Real phone number - call will be made
TEST_PHONE = "+916366821717"

def pp(label, obj):
    print(f"\n{label}:")
    print("-" * 50)
    if isinstance(obj, dict):
        print(json.dumps(obj, indent=2, default=str))
    else:
        print(obj)

def main():
    print("=" * 70)
    print("E2E TEST: FULL POST-CALL ANALYTICS FLOW")
    print("=" * 70)
    print(f"\n⚠️  This will make a REAL call to: {TEST_PHONE}")
    
    confirm = input("Continue? (y/N): ").strip().lower()
    if confirm != 'y':
        print("Aborted.")
        return
    
    client = AtomsClient()
    agent_id = None
    audience_id = None
    campaign_id = None
    
    try:
        # STEP 1: Get Phone Number
        print("\n" + "=" * 60)
        print("STEP 1: GET PHONE NUMBER")
        print("=" * 60)
        
        phones = client.get_phone_numbers()
        phone_id = phones["data"][0]["_id"]
        print(f"✅ Using: {phones['data'][0]['attributes']['phoneNumber']}")
        
        # STEP 2: Create Agent
        print("\n" + "=" * 60)
        print("STEP 2: CREATE AGENT")
        print("=" * 60)
        
        agent_response = client.new_agent(
            name=f"PostCall Test {int(time.time())}",
            prompt="""You are a friendly survey agent. Ask:
1. Are you interested in our product?
2. What is your name?
Keep it brief.""",
            description="Testing disposition metrics"
        )
        
        if hasattr(agent_response, 'data'):
            agent_id = agent_response.data if isinstance(agent_response.data, str) else agent_response.data.get('_id')
        
        print(f"✅ Agent ID: {agent_id}")
        
        # STEP 3: Configure Disposition Metrics
        print("\n" + "=" * 60)
        print("STEP 3: CONFIGURE DISPOSITION METRICS")
        print("=" * 60)
        
        config = client.set_post_call_config(
            agent_id=agent_id,
            summary_prompt="Summarize what the user said.",
            disposition_metrics=[
                {
                    "identifier": "user_interested",
                    "dispositionMetricPrompt": "Was the user interested? yes, no, or unclear",
                    "dispositionValues": {"type": "ENUM"},
                    "choices": ["yes", "no", "unclear"]
                },
                {
                    "identifier": "user_name",
                    "dispositionMetricPrompt": "What is the user's name? Return 'unknown' if not mentioned.",
                    "dispositionValues": {"type": "STRING"}
                }
            ]
        )
        pp("Config", config)
        print("✅ Disposition metrics configured")
        
        # STEP 4: Create Audience
        print("\n" + "=" * 60)
        print("STEP 4: CREATE AUDIENCE")
        print("=" * 60)
        
        audience = client.create_audience(
            name=f"PostCall Test Audience {int(time.time())}",
            phone_numbers=[TEST_PHONE],
            names=[("Test", "User")]
        )
        pp("Response", audience)
        audience_id = audience["data"]["_id"]
        print(f"✅ Audience ID: {audience_id}")
        
        time.sleep(1)
        
        # STEP 5: Create & Start Campaign
        print("\n" + "=" * 60)
        print("STEP 5: CREATE & START CAMPAIGN")
        print("=" * 60)
        
        campaign = client.new_campaign(
            name=f"PostCall Test Campaign {int(time.time())}",
            agent_id=agent_id,
            audience_id=audience_id,
            phone_ids=[phone_id],
            description="Testing disposition metrics extraction"
        )
        pp("Campaign", campaign)
        
        if hasattr(campaign, 'data'):
            campaign_id = campaign.data._id if hasattr(campaign.data, '_id') else campaign.data.get('_id')
        
        print(f"✅ Campaign ID: {campaign_id}")
        
        # Start campaign
        start_resp = client.start_campaign(campaign_id)
        pp("Start Response", start_resp)
        
        print("\n📞 Call in progress... Please answer!")
        
        # STEP 6: Wait for Call
        print("\n" + "=" * 60)
        print("STEP 6: WAITING FOR CALL TO COMPLETE")
        print("=" * 60)
        
        call_id = None
        max_wait = 90
        elapsed = 0
        
        while elapsed < max_wait:
            time.sleep(5)
            elapsed += 5
            
            # Check for calls from this campaign
            calls = client.get_calls(campaign_id=campaign_id, limit=5)
            logs = calls.get("data", {}).get("logs", [])
            
            if logs:
                call = logs[0]
                call_id = call.get("callId")
                status = call.get("status")
                print(f"  [{elapsed}s] Call {call_id}: {status}")
                
                if status in ["completed", "failed", "no_answer"]:
                    break
            else:
                print(f"  [{elapsed}s] Waiting for call...")
        
        # STEP 7: Check Analytics
        print("\n" + "=" * 60)
        print("STEP 7: CHECK POST-CALL ANALYTICS")
        print("=" * 60)
        
        if call_id:
            # Wait for analytics processing
            print("Waiting 10s for analytics...")
            time.sleep(10)
            
            final = client.get_call(call_id)
            data = final.get("data", {})
            analytics = data.get("postCallAnalytics", {})
            
            print(f"\nCall Status: {data.get('status')}")
            print(f"Duration: {data.get('duration')} seconds")
            
            if analytics.get("summary"):
                print(f"\n📝 AI Summary:\n   {analytics.get('summary')}")
            
            metrics = analytics.get("dispositionMetrics", [])
            if metrics:
                print(f"\n📊 Disposition Metrics:")
                for m in metrics:
                    print(f"   {m.get('identifier')}: {m.get('value')}")
            else:
                print("\n⚠️ No disposition metrics (call may have been too short)")
        else:
            print("❌ No call found")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        print("\n" + "=" * 60)
        print("CLEANUP")
        print("=" * 60)
        
        if campaign_id:
            try:
                client.delete_campaign(id=campaign_id)
                print(f"✅ Deleted campaign")
            except: pass
        
        if audience_id:
            try:
                client.delete_audience(audience_id)
                print(f"✅ Deleted audience")
            except: pass
        
        if agent_id:
            try:
                client.delete_agent(id=agent_id)
                print(f"✅ Deleted agent")
            except: pass
        
        print("\n" + "=" * 70)
        print("DONE")
        print("=" * 70)

if __name__ == "__main__":
    main()
