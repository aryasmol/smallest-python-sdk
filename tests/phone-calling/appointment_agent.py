"""
Appointment Reminder Agent - Runnable Server
=============================================
Run: python3 appointment_agent.py

This starts a WebSocket server. Connect with: smallestai agent chat
"""

import os
import sys

# Add SDK to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../smallest-python-sdk-feat-agent-sdk copy'))

from dotenv import load_dotenv
load_dotenv()

from loguru import logger

from smallestai.atoms.agent.nodes.output_agent import OutputAgentNode
from smallestai.atoms.agent.server import AtomsApp
from smallestai.atoms.agent.session import AgentSession
from smallestai.atoms.agent.events import (
    SDKEvent,
    SDKSystemUserJoinedEvent,
    SDKAgentEndCallEvent,
    SDKAgentTransferConversationEvent,
    TransferOption,
    TransferOptionType
)
from smallestai.atoms.agent.tools import function_tool


class AppointmentReminderAgent(OutputAgentNode):
    """Appointment reminder agent with call control."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # System prompt
        self.context.add_message({
            "role": "system",
            "content": """You are an appointment reminder agent for Dr. Smith's clinic.

Your job:
1. Remind the patient about their appointment tomorrow at 3 PM
2. Confirm they can attend
3. Answer any questions

CALL CONTROL:
- When user says "goodbye", "bye", or "thanks" → Use end_call tool
- When user asks for "real person" or "human" → Use transfer_to_human tool

Be friendly and professional."""
        })
    
    @function_tool()
    def end_call(self) -> SDKAgentEndCallEvent:
        """End the call when conversation is complete."""
        logger.info(">>> TOOL CALLED: end_call")
        return SDKAgentEndCallEvent()
    
    @function_tool()
    def transfer_to_human(self) -> SDKAgentTransferConversationEvent:
        """Transfer to human receptionist."""
        logger.info(">>> TOOL CALLED: transfer_to_human")
        return SDKAgentTransferConversationEvent(
            transfer_call_number="+916366821717",
            transfer_options=TransferOption(type=TransferOptionType.COLD_TRANSFER),
            on_hold_music="relaxing_sound"
        )


async def setup_session(session: AgentSession):
    """Configure the agent session."""
    agent = AppointmentReminderAgent(name="appointment-reminder")
    session.add_node(agent)
    
    # Start the session
    await session.start()
    
    # Register event handler for user joining
    @session.on_event("on_event_received")
    async def on_event_received(_, event: SDKEvent):
        logger.info(f"Event received: {event.type}")
        if isinstance(event, SDKSystemUserJoinedEvent):
            await agent.speak("Hello! This is a reminder from Dr. Smith's clinic about your appointment tomorrow at 3 PM. Can you confirm you'll be able to make it?")
    
    # Wait until session completes
    await session.wait_until_complete()
    logger.success("Session complete")


def main():
    print("=" * 60)
    print("APPOINTMENT REMINDER AGENT SERVER")
    print("=" * 60)
    print()
    print("Starting WebSocket server...")
    print("Connect with: smallestai agent chat")
    print()
    print("=" * 60)
    print("SPEAKING SCRIPT:")
    print("=" * 60)
    print("""
📞 Agent will greet you when you connect.

🎯 Test scenarios:
   1. "Yes I can make it" → Normal response
   2. "Thanks, goodbye" → Should call end_call tool
   3. "I need to speak to a real person" → Should call transfer

Watch console for ">>> TOOL CALLED" messages!
""")
    
    app = AtomsApp(setup_handler=setup_session)
    app.run()


if __name__ == "__main__":
    main()
