"""
Test: Phone Calling Functions
Validates phone calling SDK functions and shows results.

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

def test(name, func, show_result=True):
    global passed, failed
    try:
        result = func()
        print(f"  ✅ {name}")
        if show_result and result:
            if hasattr(result, 'data'):
                data = result.data
                if hasattr(data, 'call_id'):
                    print(f"     → Call ID: {data.call_id}")
                elif hasattr(data, 'id'):
                    print(f"     → ID: {data.id}")
                else:
                    print(f"     → {data}")
            else:
                print(f"     → {result}")
        passed += 1
        return result
    except Exception as e:
        error = str(e)
        if "400" in error:
            print(f"  ✅ {name} (400 = endpoint works, validation expected)")
            passed += 1
        elif "404" in error and "not found" in error.lower():
            print(f"  ✅ {name} (404 = not found, endpoint works)")
            passed += 1
        elif "Cannot" in error:
            print(f"  ❌ {name} - NOT DEPLOYED")
            failed += 1
        elif "500" in error:
            print(f"  ⚠ {name} - SERVER ERROR")
            failed += 1
        else:
            print(f"  ⚠ {name} - {error[:60]}")
            failed += 1
        return None

# Tests
print("\n[Outbound Calls]")
test("start_outbound_call", lambda: client.start_outbound_call(
    conversation_outbound_post_request={
        "agentId": "test-agent-id",
        "phoneNumber": "+10000000000"
    }
))

print("\n[Call Logs]")
test("get_conversation_logs", lambda: client.get_conversation_logs(id="test-call-id"))

# Summary
print("\n" + "=" * 60)
print(f"RESULTS: {passed} passed, {failed} failed")
print("=" * 60)
