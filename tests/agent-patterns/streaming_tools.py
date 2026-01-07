"""
Test: Streaming with Tool Calls
Documentation: dev/build/agents/agent-patterns/streaming.mdx

Demonstrates streaming responses with tool execution.
Run with: python tests/agent-patterns/streaming_tools.py
Then: smallestai agent chat
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
root = Path(__file__).resolve().parents[2]
load_dotenv(root / ".env")
from typing import List
from smallestai.atoms.agent.nodes import OutputAgentNode
from smallestai.atoms.agent.clients.openai import OpenAIClient
from smallestai.atoms.agent.clients.types import ToolCall
from smallestai.atoms.agent.tools import ToolRegistry, function_tool
from smallestai.atoms.agent.server import AtomsApp
from smallestai.atoms.agent.session import AgentSession


class StreamingToolAgent(OutputAgentNode):
    """Agent that streams responses and can call tools."""

    def __init__(self):
        super().__init__(name="streaming-tool-agent")
        self.llm = OpenAIClient(
            model="gpt-4o-mini",
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        # Initialize tool registry
        self.tool_registry = ToolRegistry()
        self.tool_registry.discover(self)
        self.tool_schemas = self.tool_registry.get_schemas()
        
        self.context.add_message({
            "role": "system",
            "content": "You are a helpful assistant with access to weather and calculator tools. "
                       "Use them when appropriate."
        })

    @function_tool()
    def get_weather(self, location: str, unit: str = "celsius"):
        """Get current weather for a location.
        
        Args:
            location: City and state, e.g., "San Francisco, CA"
            unit: Temperature unit (celsius or fahrenheit)
        """
        weather_data = {
            "San Francisco, CA": {"temp": 18, "conditions": "Foggy"},
            "New York, NY": {"temp": 22, "conditions": "Sunny"},
            "London, UK": {"temp": 15, "conditions": "Rainy"},
        }
        result = weather_data.get(location, {"temp": 20, "conditions": "Clear"})
        return {
            "location": location,
            "temperature": result["temp"],
            "unit": unit,
            "conditions": result["conditions"],
        }

    @function_tool()
    def calculate(self, operation: str, a: float, b: float):
        """Perform mathematical calculation.
        
        Args:
            operation: Operation to perform (add, subtract, multiply, divide)
            a: First number
            b: Second number
        """
        operations = {
            "add": lambda x, y: x + y,
            "subtract": lambda x, y: x - y,
            "multiply": lambda x, y: x * y,
            "divide": lambda x, y: x / y if y != 0 else "Error: Division by zero",
        }
        if operation not in operations:
            return {"error": f"Unknown operation: {operation}"}
        result = operations[operation](a, b)
        return {"operation": operation, "a": a, "b": b, "result": result}

    async def generate_response(self):
        """Generate response with tool calling support."""
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True,
            tools=self.tool_schemas
        )
        
        tool_calls: List[ToolCall] = []
        
        # Stream first response and collect tool calls
        async for chunk in response:
            if chunk.content:
                yield chunk.content
            if chunk.tool_calls:
                tool_calls.extend(chunk.tool_calls)
        
        # Handle tools if present
        if tool_calls:
            results = await self.tool_registry.execute(
                tool_calls=tool_calls, parallel=True
            )
            
            # Add tool calls and results to context
            self.context.add_messages([
                {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {"name": tc.name, "arguments": str(tc.arguments)},
                        }
                        for tc in tool_calls
                    ],
                },
                *[
                    {"role": "tool", "tool_call_id": tc.id, "content": str(result)}
                    for tc, result in zip(tool_calls, results)
                ],
            ])
            
            # Stream follow-up response
            final_response = await self.llm.chat(
                messages=self.context.messages, stream=True
            )
            
            async for chunk in final_response:
                if chunk.content:
                    yield chunk.content


async def setup(session: AgentSession):
    """Set up the agent session."""
    agent = StreamingToolAgent()
    session.add_node(agent)
    await session.start()
    await session.wait_until_complete()


if __name__ == "__main__":
    app = AtomsApp(setup_handler=setup)
    app.run()
