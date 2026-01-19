"""
Appointment Reminder Agent with Call Control
=============================================
Test: smallestai agent chat
"""

from smallestai.atoms.agent.nodes.output_agent import OutputAgentNode
from smallestai.atoms.agent.events import (
    SDKAgentEndCallEvent,
    SDKAgentTransferConversationEvent,
    TransferOption,
    TransferOptionType
)
from smallestai.atoms.agent.tools import function_tool


class Agent(OutputAgentNode):
    """Appointment reminder agent that can end calls and transfer to humans."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # System prompt with call control instructions
        self.context.add_message({
            "role": "system",
            "content": """You are an appointment reminder agent for Dr. Smith's clinic.

Your job:
1. Remind the patient about their appointment tomorrow at 3 PM
2. Confirm they can attend
3. Answer any questions

IMPORTANT - Call Control:
- If user says "goodbye", "bye", "thanks bye" → Call the end_call tool to hang up
- If user says "speak to human", "real person", "talk to someone" → Call transfer_to_human tool

Be friendly and professional. When ending, say goodbye first then use the tool."""
        })
    
    @function_tool()
    def end_call(self) -> SDKAgentEndCallEvent:
        """End the call gracefully. Use when the user says goodbye or the conversation is complete."""
        return SDKAgentEndCallEvent()
    
    @function_tool()
    def transfer_to_human(self) -> SDKAgentTransferConversationEvent:
        """Transfer the call to a human receptionist. Use when user asks for a real person."""
        return SDKAgentTransferConversationEvent(
            transfer_call_number="+916366821717",  # Your transfer number
            transfer_options=TransferOption(type=TransferOptionType.COLD_TRANSFER),
            on_hold_music="relaxing_sound"
        )
