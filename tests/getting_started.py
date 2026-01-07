"""
Getting Started - Single File Example
Run: python3 getting_started.py
Then in another terminal: smallestai agent chat
"""
import os
from pathlib import Path

# Load .env from project root
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / '.env')

from smallestai.atoms.agent.nodes import OutputAgentNode
from smallestai.atoms.agent.server import AtomsApp
from smallestai.atoms.agent.session import AgentSession
from smallestai.atoms.agent.clients.openai import OpenAIClient


class MyAgent(OutputAgentNode):
    def __init__(self):
        super().__init__(name="my_agent")
        
        # Initialize LLM
        self.llm = OpenAIClient(model="gpt-4o-mini")
        
        # Set system prompt
        self.context.add_message({
            "role": "system",
            "content": "You are a helpful voice assistant. Keep responses brief."
        })
    
    async def generate_response(self):
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True
        )
        async for chunk in response:
            if chunk.content:
                yield chunk.content


async def setup(session: AgentSession):
    agent = MyAgent()
    session.add_node(agent)
    await session.start()
    await session.wait_until_complete()


if __name__ == "__main__":
    app = AtomsApp(setup_handler=setup)
    print("Agent running on ws://localhost:8080")
    print("Connect with: smallestai agent chat")
    app.run()
