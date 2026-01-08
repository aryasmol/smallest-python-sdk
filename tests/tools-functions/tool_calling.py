"""
Test: Tool Calling
Documentation: dev/build/agents/tools-functions/overview.mdx

This test file validates the code examples from the Tools documentation.
Run with: python tests/tools-functions/tool_calling.py
Then: smallestai agent chat

Code source mapping:
- Lines 25-107: overview.mdx lines 39-107 "Quick Example"
- Lines 110-116: Standard AtomsApp setup
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root (works from any directory)
root = Path(__file__).resolve().parents[2]
load_dotenv(root / ".env")

# =============================================================================
# FROM: dev/build/agents/tools-functions/overview.mdx (lines 39-107)
# SECTION: "Quick Example"
# =============================================================================
from smallestai.atoms.agent.nodes import OutputAgentNode
from smallestai.atoms.agent.clients.openai import OpenAIClient
from smallestai.atoms.agent.tools import ToolRegistry, function_tool


class WeatherAgent(OutputAgentNode):
    def __init__(self):
        super().__init__(name="weather-agent")
        self.llm = OpenAIClient(model="gpt-4o-mini")
        
        # Set up tools
        self.tool_registry = ToolRegistry()
        self.tool_registry.discover(self)
        
        self.context.add_message({
            "role": "system",
            "content": "You help users check the weather."
        })
    
    @function_tool()
    def get_weather(self, location: str):
        """Get current weather for a location.
        
        Args:
            location: City name, e.g. "San Francisco, CA"
        """
        # Your API call here
        return {"temp": 72, "conditions": "Sunny"}
    
    async def generate_response(self):
        # Call LLM with tools
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True,
            tools=self.tool_registry.get_schemas()
        )
        
        tool_calls = []
        async for chunk in response:
            if chunk.content:
                yield chunk.content
            if chunk.tool_calls:
                tool_calls.extend(chunk.tool_calls)
        
        # If LLM requested tools, execute them
        if tool_calls:
            results = await self.tool_registry.execute(tool_calls=tool_calls, parallel=True)
            
            # Add results to context
            self.context.add_messages([
                {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [
                        {"id": tc.id, "type": "function", "function": {"name": tc.name, "arguments": str(tc.arguments)}}
                        for tc in tool_calls
                    ]
                },
                *[{"role": "tool", "tool_call_id": tc.id, "content": str(result)}
                  for tc, result in zip(tool_calls, results)]
            ])
            
            # Get final response
            final = await self.llm.chat(messages=self.context.messages, stream=True)
            async for chunk in final:
                if chunk.content:
                    yield chunk.content

# =============================================================================
# END: overview.mdx Quick Example
# =============================================================================


# Standard AtomsApp setup (not from docs, required to run)
from smallestai.atoms.agent.server import AtomsApp
from smallestai.atoms.agent.session import AgentSession


async def setup(session: AgentSession):
    """Set up the agent session."""
    agent = WeatherAgent()
    session.add_node(agent)
    await session.start()
    await session.wait_until_complete()


if __name__ == "__main__":
    app = AtomsApp(setup_handler=setup)
    app.run()
