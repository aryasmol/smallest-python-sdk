"""
Test: Interruption Handling
Documentation: dev/build/agents/agent-patterns/interruption-handling.mdx

Demonstrates interruption handling with is_interruptible and custom _handle_interrupt.
Run with: python tests/agent-patterns/interruption_handling.py
Then: smallestai agent chat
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


class InterruptibleAgent(OutputAgentNode):
    """Agent that handles interruptions gracefully."""

    def __init__(self):
        # Enable interruptions (this is the default)
        super().__init__(name="interruptible-agent", is_interruptible=True)
        self.llm = OpenAIClient(
            model="gpt-4o-mini",
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        self.was_interrupted = False
        self.pending_message = ""
        
        self.context.add_message({
            "role": "system",
            "content": "You are a helpful assistant. If interrupted, acknowledge it briefly."
        })

    async def _handle_interrupt(self):
        """Called when the user interrupts."""
        self.was_interrupted = True
        self.pending_message = ""
        # Call parent handler to stop playback and cancel generation
        await super()._handle_interrupt()

    async def generate_response(self):
        """Generate response, handling interruption state."""
        if self.was_interrupted:
            yield "Sorry, I was saying something. What did you need?"
            self.was_interrupted = False
            return
        
        # Normal response generation
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True
        )
        
        async for chunk in response:
            if chunk.content:
                yield chunk.content


class NonInterruptibleAgent(OutputAgentNode):
    """Agent that cannot be interrupted - for critical information."""

    def __init__(self):
        # Disable interruptions for critical messages
        super().__init__(name="non-interruptible-agent", is_interruptible=False)
        self.llm = OpenAIClient(
            model="gpt-4o-mini",
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        self.context.add_message({
            "role": "system",
            "content": "You provide important payment confirmations. Keep responses under 2 sentences."
        })

    async def generate_response(self):
        """Generate response - user must hear the full message."""
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True
        )
        
        async for chunk in response:
            if chunk.content:
                yield chunk.content


async def setup(session: AgentSession):
    """Set up the agent session with interruptible agent."""
    # Use InterruptibleAgent for normal conversation
    # Use NonInterruptibleAgent for critical information
    agent = InterruptibleAgent()
    session.add_node(agent)
    await session.start()
    await session.wait_until_complete()


if __name__ == "__main__":
    app = AtomsApp(setup_handler=setup)
    app.run()
