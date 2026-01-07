"""
Test file for LLM configuration
Run: python3 llm_start.py
Then in another terminal: smallestai agent chat
"""
import os
import asyncio
from pathlib import Path

# Load .env from project root
from dotenv import load_dotenv
env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(env_path)

from smallestai.atoms.agent.nodes import OutputAgentNode
from smallestai.atoms.agent.session import AgentSession
from smallestai.atoms.agent.clients.openai import OpenAIClient


class MyAgent(OutputAgentNode):
    def __init__(self):
        super().__init__(name="my_agent")
        
        # Initialize the LLM client (uses smallestai's OpenAI wrapper)
        self.llm = OpenAIClient(
            model="gpt-4o-mini",
            temperature=0.7
        )
        
        # Set the initial prompt
        self.context.add_message({
            "role": "system",
            "content": "You are a helpful assistant. Keep responses concise."
        })
    
    async def generate_response(self):
        # Add debug output
        print(f"[DEBUG] Messages: {len(self.context.messages)}")
        
        # Call the LLM with streaming enabled
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True
        )
        
        # Yield chunks as they arrive (required for low-latency voice)
        full_response = ""
        async for chunk in response:
            if chunk.content:
                full_response += chunk.content
                yield chunk.content
        
        print(f"[DEBUG] Response: {full_response[:100]}...")


# Create and run the session
session = AgentSession()
agent = MyAgent()
session.add_node(agent)

if __name__ == "__main__":
    print("=" * 50)
    print("LLM Test Agent")
    print("=" * 50)
    print(f"API Key: {'Set' if os.getenv('OPENAI_API_KEY') else 'NOT SET'}")
    print("Starting server on ws://localhost:8080")
    print("Connect with: smallestai agent chat")
    print("=" * 50)
    session.run()