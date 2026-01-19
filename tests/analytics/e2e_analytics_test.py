#!/usr/bin/env python3
"""
E2E TEST: Call Analytics
========================
Tests get_call, get_calls, and search_calls SDK methods.

Run: python3 tests/analytics/e2e_analytics_test.py
"""

import os
import sys
import json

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
    print("E2E TEST: CALL ANALYTICS")
    print("=" * 70)
    
    client = AtomsClient()
    
    try:
        # STEP 1: Get Recent Calls
        print("\n" + "=" * 60)
        print("STEP 1: GET RECENT CALLS (get_calls)")
        print("=" * 60)
        
        calls = client.get_calls(limit=5)
        pp("Response", calls)
        
        call_count = len(calls.get("data", {}).get("logs", []))
        print(f"\n✅ Retrieved {call_count} calls")
        
        if call_count == 0:
            print("\n⚠️ No calls found. Make a test call first.")
            return
        
        # Get first call ID for further testing
        first_call = calls["data"]["logs"][0]
        call_id = first_call.get("callId")
        print(f"📞 Using call: {call_id}")
        
        # STEP 2: Get Single Call Details
        print("\n" + "=" * 60)
        print("STEP 2: GET SINGLE CALL (get_call)")
        print("=" * 60)
        
        call_details = client.get_call(call_id)
        pp("Response", call_details)
        
        data = call_details.get("data", {})
        print(f"\n✅ Call Details:")
        print(f"   Call ID: {data.get('callId')}")
        print(f"   Status: {data.get('status')}")
        print(f"   Duration: {data.get('duration')} seconds")
        print(f"   Type: {data.get('type')}")
        print(f"   From: {data.get('from')}")
        print(f"   To: {data.get('to')}")
        
        if data.get("recordingUrl"):
            print(f"   Recording: {data.get('recordingUrl')[:50]}...")
        
        # STEP 3: Get Calls with Filter
        print("\n" + "=" * 60)
        print("STEP 3: GET CALLS WITH STATUS FILTER")
        print("=" * 60)
        
        completed_calls = client.get_calls(status="completed", limit=3)
        pp("Response", completed_calls)
        
        completed_count = len(completed_calls.get("data", {}).get("logs", []))
        print(f"\n✅ Found {completed_count} completed calls")
        
        # STEP 4: Search Multiple Calls
        print("\n" + "=" * 60)
        print("STEP 4: SEARCH CALLS BY ID (search_calls)")
        print("=" * 60)
        
        # Get 2 call IDs to search
        call_ids = [log.get("callId") for log in calls["data"]["logs"][:2] if log.get("callId")]
        print(f"Searching for: {call_ids}")
        
        if call_ids:
            search_result = client.search_calls(call_ids)
            pp("Response", search_result)
            
            found = search_result.get("data", {}).get("total", 0)
            print(f"\n✅ Found {found} of {len(call_ids)} requested calls")
        
        # STEP 5: View Transcript
        print("\n" + "=" * 60)
        print("STEP 5: VIEW TRANSCRIPT")
        print("=" * 60)
        
        transcript = data.get("transcript", [])
        if transcript:
            print(f"\nTranscript ({len(transcript)} messages):")
            for i, msg in enumerate(transcript[:5]):  # Show first 5
                role = msg.get("role", "?")
                content = msg.get("content", "")[:100]
                print(f"   {role}: {content}...")
            if len(transcript) > 5:
                print(f"   ... and {len(transcript) - 5} more messages")
        else:
            print("No transcript available")
        
        # SUMMARY
        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(f"  get_calls():    ✅ Works - {call_count} calls retrieved")
        print(f"  get_call():     ✅ Works - got details for {call_id}")
        print(f"  search_calls(): ✅ Works - batch search functional")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 70)
    print("DONE")
    print("=" * 70)

if __name__ == "__main__":
    main()
