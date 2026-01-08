"""
Test: Calling & Campaigns Functions
Tests all SDK calling-related functions to see which work.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("SMALLEST_API_KEY")
if not api_key:
    print("ERROR: SMALLEST_API_KEY not found")
    sys.exit(1)

from smallestai.atoms import AtomsClient

print("=" * 60)
print("TEST: Calling & Campaigns Functions")
print("=" * 60)

client = AtomsClient()
results = []

def test_endpoint(name, func):
    """Test if endpoint exists (not 404) and returns something."""
    try:
        result = func()
        results.append((name, "✅ WORKS", type(result).__name__))
        return True
    except Exception as e:
        error = str(e)
        if "Cannot POST" in error or "Cannot GET" in error or "Cannot DELETE" in error:
            results.append((name, "❌ 404 - NOT DEPLOYED", ""))
        elif "400" in error:
            results.append((name, "✅ WORKS (400 = validation)", ""))
        elif "404" in error and "not found" in error.lower():
            results.append((name, "✅ WORKS (resource not found)", ""))
        elif "500" in error:
            results.append((name, "⚠ 500 SERVER ERROR", ""))
        else:
            results.append((name, f"⚠ {error[:50]}", ""))
        return False

# --- OUTBOUND CALLS ---
print("\n[Outbound Calls]")
test_endpoint("start_outbound_call", lambda: client.start_outbound_call(
    conversation_outbound_post_request={"agentId": "fake", "phoneNumber": "+10000000000"}
))

# --- CAMPAIGNS ---
print("\n[Campaigns]")
test_endpoint("get_campaigns", lambda: client.get_campaigns(campaign_get_request={}))
test_endpoint("create_campaign", lambda: client.create_campaign(
    campaign_post_request={"name": "Test", "agentId": "fake", "audienceId": "fake"}
))
test_endpoint("get_campaign_by_id", lambda: client.get_campaign_by_id(id="fake-id"))
test_endpoint("start_campaign", lambda: client.start_campaign(id="fake-id"))
test_endpoint("pause_campaign", lambda: client.pause_campaign(id="fake-id"))
test_endpoint("delete_campaign", lambda: client.delete_campaign(id="fake-id"))

# --- CONVERSATION LOGS ---
print("\n[Logs]")
test_endpoint("get_conversation_logs", lambda: client.get_conversation_logs(id="fake-id"))

# Print summary
print("\n" + "=" * 60)
print("SUMMARY")
print("=" * 60)
working = 0
missing = 0
for name, status, note in results:
    print(f"  {status[:20]:20} {name}")
    if "WORKS" in status:
        working += 1
    if "404" in status:
        missing += 1

print(f"\n  Working: {working}/{len(results)}")
print(f"  Missing (404): {missing}/{len(results)}")
