"""
END-TO-END OUTBOUND CALL TEST WITH CALL CONTROL
================================================
Tests outbound calling with an agent that can:
- End calls gracefully (on "goodbye")
- Transfer to human (on "speak to human")

Includes a speaking script to test all features.

Run: python3 tests/phone-calling/test_e2e_call_control.py
"""

import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../smallest-python-sdk-feat-agent-sdk copy'))

from dotenv import load_dotenv
load_dotenv()

from smallestai.atoms import AtomsClient
from smallestai.atoms.agent.nodes.output_agent import OutputAgentNode
from smallestai.atoms.agent.events import (
    SDKAgentEndCallEvent,
    SDKAgentTransferConversationEvent,
    TransferOption,
    TransferOptionType
)
from smallestai.atoms.agent.tools import ToolRegistry, function_tool
from smallestai.atoms.agent.context import ContextManager

print("=" * 60)
print("E2E OUTBOUND CALL TEST WITH CALL CONTROL")
print("=" * 60)

# =============================================================================
# STEP 1: Verify SDK Imports
# =============================================================================
print("\n[Step 1] Verifying SDK imports...")

try:
    # Test all imports work
    assert OutputAgentNode is not None
    assert SDKAgentEndCallEvent is not None
    assert SDKAgentTransferConversationEvent is not None
    assert TransferOption is not None
    assert function_tool is not None
    print("  ✅ All call control imports work")
except Exception as e:
    print(f"  ❌ Import error: {e}")
    sys.exit(1)

# =============================================================================
# STEP 2: Define Agent with Call Control
# =============================================================================
print("\n[Step 2] Defining agent with call control...")

class AppointmentReminderAgent(OutputAgentNode):
    """Agent that reminds about appointments and can end/transfer calls."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Set system prompt
        self.context.add_message({
            "role": "system",
            "content": """You are an appointment reminder agent for Dr. Smith's clinic.
            
Your job:
1. Remind the patient about their appointment tomorrow at 3 PM
2. Confirm they can attend
3. Answer any questions about the appointment

IMPORTANT BEHAVIORS:
- If user says "goodbye", "bye", or "thanks, bye" -> End the call politely
- If user says "speak to human", "real person", or "talk to someone" -> Transfer to receptionist
- Be friendly and professional"""
        })
        
        # Register tools
        self.tool_registry = ToolRegistry()
        self.tool_registry.discover(self)
    
    @function_tool()
    def end_call(self):
        """End the call gracefully when the conversation is complete."""
        return SDKAgentEndCallEvent()
    
    @function_tool()
    def transfer_to_receptionist(self):
        """Transfer the call to a human receptionist."""
        return SDKAgentTransferConversationEvent(
            transfer_call_number="+916366821717",  # Replace with real number
            transfer_options=TransferOption(type=TransferOptionType.COLD_TRANSFER),
            on_hold_music="relaxing_sound"
        )

print("  ✅ AppointmentReminderAgent class defined")

# =============================================================================
# STEP 3: Test Agent Instantiation
# =============================================================================
print("\n[Step 3] Testing agent instantiation...")

try:
    agent = AppointmentReminderAgent(name="appointment-reminder")
    print(f"  Agent name: {agent.name}")
    print(f"  Context messages: {len(agent.context.messages)}")
    print("  ✅ Agent instantiated successfully")
except Exception as e:
    print(f"  ❌ Agent instantiation failed: {e}")

# =============================================================================
# STEP 4: Test Event Creation
# =============================================================================
print("\n[Step 4] Testing event creation...")

try:
    end_event = SDKAgentEndCallEvent()
    print(f"  End call event type: {end_event.type}")
    
    transfer_event = SDKAgentTransferConversationEvent(
        transfer_call_number="+916366821717",
        transfer_options=TransferOption(type=TransferOptionType.COLD_TRANSFER),
        on_hold_music="relaxing_sound"
    )
    print(f"  Transfer event type: {transfer_event.type}")
    print(f"  Transfer to: {transfer_event.transfer_call_number}")
    print("  ✅ Events created successfully")
except Exception as e:
    print(f"  ❌ Event creation failed: {e}")

# =============================================================================
# STEP 5: Make Outbound Call
# =============================================================================
print("\n[Step 5] Making outbound call...")

# Configuration - Use an agent with phone linked
AGENT_ID = "6961267bba25219c200d78b8"  # Agent with phone number linked
PHONE_NUMBER = "+916366821717"  # Your test phone number

client = AtomsClient()

try:
    response = client.start_outbound_call(
        conversation_outbound_post_request={
            "agentId": AGENT_ID,
            "phoneNumber": PHONE_NUMBER
        }
    )
    
    conversation_id = response.data.conversation_id
    print(f"  Call ID: {conversation_id}")
    print(f"  Calling: {PHONE_NUMBER}")
    print("  ✅ Call initiated!")
    
except Exception as e:
    print(f"  ❌ Call failed: {e}")
    conversation_id = None

# =============================================================================
# SPEAKING SCRIPT
# =============================================================================
print("\n" + "=" * 60)
print("SPEAKING SCRIPT - Test these scenarios when you answer:")
print("=" * 60)

print("""
📞 WHEN YOU ANSWER THE CALL:

The agent should say something like:
"Hello, this is a reminder from Dr. Smith's clinic about your 
appointment tomorrow at 3 PM. Can you confirm you'll attend?"

---

🎯 SCENARIO 1: Normal conversation flow
   You say: "Yes, I can make it"
   Agent: Should confirm and maybe ask if you have questions

---

🎯 SCENARIO 2: Test END CALL
   You say: "Thanks, goodbye"
   Agent: Should say goodbye and END the call
   
   Alternative phrases to test:
   - "Bye"
   - "That's all, thanks"
   - "I need to go now"

---

🎯 SCENARIO 3: Test TRANSFER TO HUMAN
   You say: "I want to speak to a real person"
   Agent: Should say "I'll transfer you" and TRANSFER the call
   
   Alternative phrases to test:
   - "Let me talk to someone"
   - "Can I speak to the receptionist?"
   - "I need a human"

---

📝 WHAT TO OBSERVE:
1. Does agent respond correctly?
2. Does "goodbye" trigger call ending?
3. Does "speak to human" trigger transfer?

Press Ctrl+C when done testing.
""")

# Wait for test
if conversation_id:
    print("\nCall is active. Follow the script above...")
    try:
        while True:
            time.sleep(5)
    except KeyboardInterrupt:
        print("\n\nTest complete!")
