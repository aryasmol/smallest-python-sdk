"""
Test: Interruption Handling
Documentation: dev/build/agents/agent-patterns/interruption-handling.mdx

This test file validates interruption handling patterns.
Run with: python tests/agent-patterns/interruption_handling.py
Then: smallestai agent chat

Code source mapping:
- Lines 31-38: interruption-handling.mdx lines 17-24 "Default Behavior"
- Lines 54-62: interruption-handling.mdx lines 30-37 "Disabling Interruptions"
- Lines 41-52: interruption-handling.mdx lines 49-61 "Custom Interrupt Handling"
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
root = Path(__file__).resolve().parents[2]
load_dotenv(root / ".env")

from smallestai.atoms.agent.nodes import OutputAgentNode
from smallestai.atoms.agent.clients.openai import OpenAIClient
from smallestai.atoms.agent.server import AtomsApp
from smallestai.atoms.agent.session import AgentSession


# =============================================================================
# FROM: interruption-handling.mdx lines 17-24
# SECTION: "Default Behavior" - is_interruptible=True
# =============================================================================
class MyAgent(OutputAgentNode):
    def __init__(self):
        super().__init__(
            name="my-agent",
            is_interruptible=True  # Default
        )
        self.llm = OpenAIClient(model="gpt-4o-mini")
        
        # FROM: interruption-handling.mdx lines 49-61 "Custom Interrupt Handling"
        self.was_interrupted = False
        self.pending_message = ""
        
        self.context.add_message({
            "role": "system",
            "content": "You are a helpful assistant."
        })

    # =========================================================================
    # FROM: interruption-handling.mdx lines 56-61
    # SECTION: "Custom Interrupt Handling"
    # =========================================================================
    async def _handle_interrupt(self):
        """Called when the user interrupts."""
        self.was_interrupted = True
        
        # Clear any pending state
        self.pending_message = ""
        
        await super()._handle_interrupt()
    # =========================================================================
    # END: interruption-handling.mdx Custom Interrupt Handling
    # =========================================================================

    async def generate_response(self):
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True
        )
        async for chunk in response:
            if chunk.content:
                yield chunk.content
# =============================================================================
# END: interruption-handling.mdx Default Behavior
# =============================================================================


# =============================================================================
# FROM: interruption-handling.mdx lines 30-37
# SECTION: "Disabling Interruptions"
# =============================================================================
class PaymentAgent(OutputAgentNode):
    def __init__(self):
        super().__init__(
            name="payment-agent",
            is_interruptible=False  # User must hear the full message
        )
        self.llm = OpenAIClient(model="gpt-4o-mini")
        
        self.context.add_message({
            "role": "system",
            "content": "You provide payment confirmations. Keep responses short."
        })

    async def generate_response(self):
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True
        )
        async for chunk in response:
            if chunk.content:
                yield chunk.content
# =============================================================================
# END: interruption-handling.mdx Disabling Interruptions
# =============================================================================


# Standard AtomsApp setup (not from docs)
async def setup(session: AgentSession):
    # Using interruptible agent for demo
    agent = MyAgent()
    session.add_node(agent)
    await session.start()
    await session.wait_until_complete()


if __name__ == "__main__":
    app = AtomsApp(setup_handler=setup)
    app.run()
