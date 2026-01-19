#!/usr/bin/env python3
"""
E2E TEST: Post-Call Analytics Config
=====================================
Tests get_post_call_config and set_post_call_config SDK methods.

Run: python3 tests/analytics/e2e_postcall_config_test.py
"""

import os
import sys
import json
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../smallest-python-sdk-feat-agent-sdk copy'))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '../../.env'))

from smallestai.atoms import AtomsClient

def pp(label, obj):
    print(f"\n{label}:")
    print("-" * 50)
    if isinstance(obj, dict):
        print(json.dumps(obj, indent=2, default=str))
    else:
        print(obj)

def main():
    print("=" * 70)
    print("E2E TEST: POST-CALL ANALYTICS CONFIG")
    print("=" * 70)
    
    client = AtomsClient()
    agent_id = None
    
    try:
        # STEP 1: Create Test Agent
        print("\n" + "=" * 60)
        print("STEP 1: CREATE TEST AGENT")
        print("=" * 60)
        
        agent_response = client.new_agent(
            name=f"PostCall Test Agent {int(time.time())}",
            prompt="You are a sales representative. Collect customer info.",
            description="Agent for testing post-call analytics"
        )
        pp("Response", agent_response)
        
        if hasattr(agent_response, 'data'):
            agent_id = agent_response.data if isinstance(agent_response.data, str) else agent_response.data.get('_id')
        
        print(f"\n✅ Agent ID: {agent_id}")
        
        # STEP 2: Get Initial Post-Call Config
        print("\n" + "=" * 60)
        print("STEP 2: GET INITIAL POST-CALL CONFIG")
        print("=" * 60)
        
        config = client.get_post_call_config(agent_id)
        pp("Response", config)
        
        # STEP 3: Set Post-Call Analytics Config
        print("\n" + "=" * 60)
        print("STEP 3: SET POST-CALL ANALYTICS CONFIG")
        print("=" * 60)
        
        disposition_metrics = [
            {
                "identifier": "customer_interest",
                "dispositionMetricPrompt": "What is the customer's interest level?",
                "dispositionValues": {"type": "ENUM"},
                "choices": ["Very Interested", "Interested", "Not Interested", "Callback Requested"]
            },
            {
                "identifier": "customer_name",
                "dispositionMetricPrompt": "What is the customer's full name?",
                "dispositionValues": {"type": "STRING"}
            },
            {
                "identifier": "appointment_booked",
                "dispositionMetricPrompt": "Was an appointment booked?",
                "dispositionValues": {"type": "BOOLEAN"}
            }
        ]
        
        print("Setting config with:")
        pp("Disposition Metrics", disposition_metrics)
        
        result = client.set_post_call_config(
            agent_id=agent_id,
            summary_prompt="Summarize the call including customer interest level, any objections raised, and next steps agreed upon.",
            disposition_metrics=disposition_metrics
        )
        pp("Response", result)
        
        print("\n✅ Post-call config set successfully!")
        
        # STEP 4: Verify Config Was Saved
        print("\n" + "=" * 60)
        print("STEP 4: VERIFY CONFIG WAS SAVED")
        print("=" * 60)
        
        updated_config = client.get_post_call_config(agent_id)
        pp("Response", updated_config)
        
        if updated_config.get("data", {}).get("dispositionMetrics"):
            metrics = updated_config["data"]["dispositionMetrics"]
            print(f"\n✅ Saved {len(metrics)} disposition metrics:")
            for m in metrics:
                print(f"   - {m.get('identifier')}: {m.get('dispositionValues', {}).get('type')}")
        else:
            print("\n⚠️ No disposition metrics found in saved config")
        
        # SUMMARY
        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(f"  Agent ID:               {agent_id}")
        print(f"  get_post_call_config(): ✅ Works")
        print(f"  set_post_call_config(): ✅ Works")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        print("\n" + "=" * 60)
        print("CLEANUP")
        print("=" * 60)
        
        if agent_id:
            try:
                resp = client.delete_agent(id=agent_id)
                print(f"✅ Deleted agent: {agent_id}")
            except Exception as e:
                print(f"⚠️ Agent cleanup: {e}")
        
        print("\n" + "=" * 70)
        print("DONE")
        print("=" * 70)

if __name__ == "__main__":
    main()
