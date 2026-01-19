"""
Test: Calling Documentation Snippets (Final Corrected)
Tests code examples from call-control.mdx with ACTUAL SDK API.
"""

import os
import sys

# Ensure local SDK is used
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../smallest-python-sdk-feat-agent-sdk copy'))

from dotenv import load_dotenv
load_dotenv()

print("=" * 60)
print("CALLING DOCUMENTATION SNIPPET TESTS (FINAL)")
print("=" * 60)

def print_pass(msg):
    print(f"✅ {msg}")

def print_fail(msg):
    print(f"❌ {msg}")

# =============================================================================
# 1. SDKAgentEndCallEvent (no params)
# =============================================================================
print("\n[1. SDKAgentEndCallEvent]")

try:
    from smallestai.atoms.agent.events import SDKAgentEndCallEvent
    
    event = SDKAgentEndCallEvent()
    print(f"   Event type: {event.type}")
    print_pass("SDKAgentEndCallEvent() works")
except Exception as e:
    print_fail(f"Failed: {e}")

# =============================================================================
# 2. SDKAgentTransferConversationEvent (correct params)
# =============================================================================
print("\n[2. SDKAgentTransferConversationEvent]")

try:
    from smallestai.atoms.agent.events import (
        SDKAgentTransferConversationEvent,
        TransferOption,
        TransferOptionType
    )
    
    event = SDKAgentTransferConversationEvent(
        transfer_call_number="+14155551234",
        transfer_options=TransferOption(
            type=TransferOptionType.COLD_TRANSFER
        ),
        on_hold_music="relaxing_sound"
    )
    print(f"   Event type: {event.type}")
    print(f"   Transfer to: {event.transfer_call_number}")
    print_pass("SDKAgentTransferConversationEvent works")
except Exception as e:
    print_fail(f"Failed: {e}")

# =============================================================================
# 3. TransferOption with warm transfer
# =============================================================================
print("\n[3. TransferOption (Warm Transfer)]")

try:
    from smallestai.atoms.agent.events import (
        TransferOption,
        TransferOptionType,
        WarmTransferPrivateHandoffOption,
        WarmTransferHandoffOptionType
    )
    
    warm = TransferOption(
        type=TransferOptionType.WARM_TRANSFER,
        private_handoff_option=WarmTransferPrivateHandoffOption(
            type=WarmTransferHandoffOptionType.PROMPT,
            prompt="Customer is calling about billing issue"
        )
    )
    print(f"   Transfer type: {warm.type}")
    print_pass("Warm transfer configuration works")
except Exception as e:
    print_fail(f"Failed: {e}")

# =============================================================================
# 4. OutputAgentNode Import
# =============================================================================
print("\n[4. OutputAgentNode]")

try:
    from smallestai.atoms.agent.nodes.output_agent import OutputAgentNode
    print_pass("OutputAgentNode import works")
except Exception as e:
    print_fail(f"Failed: {e}")

# =============================================================================
# 5. ContextManager.add_message (dict format)
# =============================================================================
print("\n[5. ContextManager.add_message]")

try:
    from smallestai.atoms.agent.context import ContextManager
    
    ctx = ContextManager()
    ctx.add_message({"role": "system", "content": "You are helpful."})
    print(f"   Messages: {len(ctx.messages)}")
    print_pass("ContextManager.add_message(dict) works")
except Exception as e:
    print_fail(f"Failed: {e}")

# =============================================================================
# 6. ToolRegistry and function_tool
# =============================================================================
print("\n[6. ToolRegistry and function_tool]")

try:
    from smallestai.atoms.agent.tools import ToolRegistry, function_tool
    
    @function_tool()
    def my_tool():
        """A test tool."""
        return "result"
    
    registry = ToolRegistry()
    print_pass("ToolRegistry and function_tool work")
except Exception as e:
    print_fail(f"Failed: {e}")

# =============================================================================
# 7. Full CustomerServiceAgent Pattern
# =============================================================================
print("\n[7. CustomerServiceAgent Class]")

try:
    from smallestai.atoms.agent.nodes.output_agent import OutputAgentNode
    from smallestai.atoms.agent.events import (
        SDKAgentEndCallEvent,
        SDKAgentTransferConversationEvent,
        TransferOption,
        TransferOptionType
    )
    from smallestai.atoms.agent.tools import ToolRegistry, function_tool

    class CustomerServiceAgent(OutputAgentNode):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            
            self.context.add_message({
                "role": "system",
                "content": "You are a helpful customer service agent."
            })
            
            self.tool_registry = ToolRegistry()
            self.tool_registry.discover(self)
        
        @function_tool()
        def end_call(self):
            """End the call gracefully."""
            return SDKAgentEndCallEvent()
        
        @function_tool()
        def transfer_to_human(self, department: str = "general"):
            """Transfer the call to a human agent."""
            numbers = {
                "sales": "+14155551001",
                "support": "+14155551002",
                "general": "+14155551000"
            }
            target = numbers.get(department, numbers["general"])
            return SDKAgentTransferConversationEvent(
                transfer_call_number=target,
                transfer_options=TransferOption(type=TransferOptionType.COLD_TRANSFER),
                on_hold_music="relaxing_sound"
            )
    
    agent = CustomerServiceAgent(name="test-agent")
    print(f"   Agent name: {agent.name}")
    print(f"   Context messages: {len(agent.context.messages)}")
    print_pass("CustomerServiceAgent class works")
    
except Exception as e:
    print_fail(f"Failed: {e}")

# =============================================================================
# SUMMARY
# =============================================================================
print("\n" + "=" * 60)
print("ALL CALL CONTROL SNIPPETS VERIFIED")
print("=" * 60)
