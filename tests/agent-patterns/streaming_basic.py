"""
Test: Basic Streaming
Documentation: dev/build/agents/agent-patterns/streaming.mdx

Demonstrates basic streaming response generation.
Run with: python tests/agent-patterns/streaming_basic.py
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


class StreamingAgent(OutputAgentNode):
    """Agent that streams responses word-by-word."""

    def __init__(self):
        super().__init__(name="streaming-agent")
        self.llm = OpenAIClient(
            model="gpt-4o-mini",
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        self.context.add_message({
            "role": "system",
            "content": "You are a helpful assistant. Keep responses brief and conversational."
        })

    async def generate_response(self):
        """Stream response chunks as they're generated."""
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True  # Required for streaming
        )
        
        async for chunk in response:
            if chunk.content:
                yield chunk.content  # Sent to TTS immediately


async def setup(session: AgentSession):
    """Set up the agent session."""
    agent = StreamingAgent()
    session.add_node(agent)
    await session.start()
    await session.wait_until_complete()


if __name__ == "__main__":
    app = AtomsApp(setup_handler=setup)
    app.run()
