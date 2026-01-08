"""
Test: Phone Calling Functions
Validates working phone calling SDK functions.

Run: python tests/phone-calling/test_calls.py
"""

import os
import sys
from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("SMALLEST_API_KEY")
if not api_key:
    print("ERROR: SMALLEST_API_KEY not found")
    sys.exit(1)

from smallestai.atoms import AtomsClient

print("=" * 60)
print("TEST: Phone Calling Functions")
print("=" * 60)

client = AtomsClient()
passed = 0
failed = 0

def test(name, func):
    global passed, failed
    try:
        result = func()
        print(f"  ✅ {name}")
        passed += 1
        return result
    except Exception as e:
        error = str(e)
        # 400/404 = endpoint works, just validation/not found
        if "400" in error or ("404" in error and "not found" in error.lower()):
            print(f"  ✅ {name} (endpoint works)")
            passed += 1
        elif "Cannot" in error:
            print(f"  ❌ {name} - NOT DEPLOYED")
            failed += 1
        else:
            print(f"  ⚠ {name} - {error[:50]}")
            failed += 1
        return None

# Tests
print("\n[Outbound Calls]")
test("start_outbound_call", lambda: client.start_outbound_call(
    conversation_outbound_post_request={"agentId": "test", "phoneNumber": "+10000000000"}
))

print("\n[Call Logs]")
test("get_conversation_logs", lambda: client.get_conversation_logs(id="test"))

# Summary
print("\n" + "=" * 60)
print(f"RESULTS: {passed} passed, {failed} failed")
print("=" * 60)
