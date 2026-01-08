"""
Test: Streaming with Tools
Documentation: dev/build/agents/agent-patterns/streaming.mdx

This test file validates the streaming with tools pattern.
Run with: python tests/agent-patterns/streaming_tools.py
Then: smallestai agent chat

Code source mapping:
- Lines 50-92: streaming.mdx lines 35-85 "Streaming with Tools"
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
root = Path(__file__).resolve().parents[2]
load_dotenv(root / ".env")

from smallestai.atoms.agent.nodes import OutputAgentNode
from smallestai.atoms.agent.clients.openai import OpenAIClient
from smallestai.atoms.agent.tools import ToolRegistry, function_tool
from smallestai.atoms.agent.server import AtomsApp
from smallestai.atoms.agent.session import AgentSession


class StreamingToolAgent(OutputAgentNode):
    def __init__(self):
        super().__init__(name="streaming-tool-agent")
        self.llm = OpenAIClient(model="gpt-4o-mini")
        
        self.tool_registry = ToolRegistry()
        self.tool_registry.discover(self)
        self.tool_schemas = self.tool_registry.get_schemas()  # Used in docs example
        
        self.context.add_message({
            "role": "system",
            "content": "You help users check weather. Use the get_weather tool."
        })

    @function_tool()
    def get_weather(self, location: str):
        """Get current weather for a location.
        
        Args:
            location: City name, e.g. "San Francisco, CA"
        """
        return {"temp": 72, "conditions": "Sunny", "location": location}

    # =========================================================================
    # FROM: streaming.mdx lines 35-85
    # SECTION: "Streaming with Tools"
    # =========================================================================
    async def generate_response(self):
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True,
            tools=self.tool_schemas
        )
        
        tool_calls = []
        
        # Stream first response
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
    # =========================================================================
    # END: streaming.mdx Streaming with Tools
    # =========================================================================


# Standard AtomsApp setup (not from docs)
async def setup(session: AgentSession):
    agent = StreamingToolAgent()
    session.add_node(agent)
    await session.start()
    await session.wait_until_complete()


if __name__ == "__main__":
    app = AtomsApp(setup_handler=setup)
    app.run()
