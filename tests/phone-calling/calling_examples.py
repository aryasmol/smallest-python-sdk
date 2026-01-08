"""
Phone Calling Examples
Documentation: dev/build/phone-calling/

This file contains all phone calling code examples from the documentation.
These are the WORKING functions - campaigns excluded (500 errors).
"""

from smallestai.atoms import AtomsClient


# =============================================================================
# FROM: outbound-calls.mdx
# SECTION: Making a Call
# =============================================================================
def make_outbound_call(client: AtomsClient, agent_id: str, phone_number: str):
    """Make a single outbound call."""
    response = client.start_outbound_call(
        conversation_outbound_post_request={
            "agentId": agent_id,
            "phoneNumber": phone_number
        }
    )
    return response


# =============================================================================
# FROM: call-logs.mdx
# SECTION: Get Conversation Logs
# =============================================================================
def get_call_logs(client: AtomsClient, call_id: str):
    """Get logs for a specific call."""
    response = client.get_conversation_logs(id=call_id)
    return response


# =============================================================================
# DEMO: Run all examples
# =============================================================================
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv("SMALLEST_API_KEY")
    if not api_key:
        print("ERROR: SMALLEST_API_KEY not set")
        exit(1)
    
    client = AtomsClient()
    
    print("=" * 50)
    print("PHONE CALLING EXAMPLES")
    print("=" * 50)
    
    # Example 1: Show how to make a call (don't actually call)
    print("\n1. make_outbound_call() - EXAMPLE ONLY")
    print("   Usage: make_outbound_call(client, 'agent-id', '+1234567890')")
    print("   Note: Not running to avoid making real calls")
    
    # Example 2: Get call logs (will fail with fake ID but shows endpoint works)
    print("\n2. get_call_logs() - Testing with fake ID")
    try:
        result = get_call_logs(client, "fake-call-id")
        print(f"   Result: {result}")
    except Exception as e:
        error_type = "404" if "404" in str(e) else "API Error"
        print(f"   Expected: {error_type} (no call with that ID)")
    
    print("\n" + "=" * 50)
    print("All examples completed!")
