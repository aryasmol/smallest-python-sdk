"""
Test: Tool Calling Basics
Documentation: dev/build/agents/tools-functions/overview.mdx

Demonstrates ToolRegistry, @function_tool decorator, and execution.
Run with: python tests/tools-functions/tool_calling.py
Then: smallestai agent chat
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root (works from any directory)
root = Path(__file__).resolve().parents[2]
load_dotenv(root / ".env")
from typing import List
from smallestai.atoms.agent.nodes import OutputAgentNode
from smallestai.atoms.agent.clients.openai import OpenAIClient
from smallestai.atoms.agent.clients.types import ToolCall
from smallestai.atoms.agent.tools import ToolRegistry, function_tool
from smallestai.atoms.agent.server import AtomsApp
from smallestai.atoms.agent.session import AgentSession


class ToolAgent(OutputAgentNode):
    """Agent demonstrating tool registration and execution."""

    def __init__(self):
        super().__init__(name="tool-agent")
        self.llm = OpenAIClient(
            model="gpt-4o-mini",
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        # Set up tools
        self.tool_registry = ToolRegistry()
        self.tool_registry.discover(self)
        
        self.context.add_message({
            "role": "system",
            "content": "You help users check the weather and do calculations."
        })

    @function_tool()
    def get_weather(self, location: str):
        """Get current weather for a location.
        
        Args:
            location: City name, e.g. "San Francisco, CA"
        """
        # Simulated API call
        return {"temp": 72, "conditions": "Sunny", "location": location}

    @function_tool()
    def calculate(self, expression: str):
        """Evaluate a mathematical expression.
        
        Args:
            expression: Math expression like "2 + 2" or "10 * 5"
        """
        try:
            result = eval(expression)
            return {"expression": expression, "result": result}
        except Exception as e:
            return {"expression": expression, "error": str(e)}

    async def generate_response(self):
        """Generate response with tool support."""
        # Call LLM with tools
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True,
            tools=self.tool_registry.get_schemas()
        )
        
        tool_calls: List[ToolCall] = []
        async for chunk in response:
            if chunk.content:
                yield chunk.content
            if chunk.tool_calls:
                tool_calls.extend(chunk.tool_calls)
        
        # If LLM requested tools, execute them
        if tool_calls:
            results = await self.tool_registry.execute(
                tool_calls=tool_calls, parallel=True
            )
            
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
                *[
                    {"role": "tool", "tool_call_id": tc.id, "content": str(result)}
                    for tc, result in zip(tool_calls, results)
                ]
            ])
            
            # Get final response with tool results
            final = await self.llm.chat(
                messages=self.context.messages, stream=True
            )
            async for chunk in final:
                if chunk.content:
                    yield chunk.content


async def setup(session: AgentSession):
    """Set up the agent session."""
    agent = ToolAgent()
    session.add_node(agent)
    await session.start()
    await session.wait_until_complete()


if __name__ == "__main__":
    app = AtomsApp(setup_handler=setup)
    app.run()
