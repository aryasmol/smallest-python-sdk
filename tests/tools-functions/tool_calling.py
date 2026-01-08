"""
Test: Tool Calling & Execution
Documentation:
  - dev/build/agents/tools-functions/overview.mdx
  - dev/build/agents/tools-functions/executing-tools.mdx

This test file validates the code examples from both Tools documentation pages.
Run with: python tests/tools-functions/tool_calling.py
Then: smallestai agent chat

Code source mapping:
- Lines 31-40:  overview.mdx lines 45-57, executing-tools.mdx lines 13-20 (ToolRegistry setup)
- Lines 42-53:  overview.mdx lines 59-67, executing-tools.mdx lines 22-25 (@function_tool)
- Lines 55-98:  overview.mdx lines 69-106, executing-tools.mdx lines 48-118 (generate_response)

Parallel execution (executing-tools.mdx lines 133-138):
- parallel=True  → Tools run concurrently (faster, use when tools are independent)
- parallel=False → Tools run sequentially (use when tools depend on each other)
  ⚠️ WARNING: If your tools have dependencies (e.g., get_user_id → get_user_orders),
  using parallel=True will BREAK because the second tool runs before the first finishes.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root (works from any directory)
root = Path(__file__).resolve().parents[2]
load_dotenv(root / ".env")

# =============================================================================
# FROM: overview.mdx lines 40-43, executing-tools.mdx lines 10-11
# SECTION: Imports
# =============================================================================
from smallestai.atoms.agent.nodes import OutputAgentNode
from smallestai.atoms.agent.clients.openai import OpenAIClient
from smallestai.atoms.agent.tools import ToolRegistry, function_tool


class WeatherAgent(OutputAgentNode):
    def __init__(self):
        super().__init__(name="weather-agent")
        self.llm = OpenAIClient(model="gpt-4o-mini")
        
        # =====================================================================
        # FROM: overview.mdx lines 50-52, executing-tools.mdx lines 18-20
        # SECTION: Set up tools
        # =====================================================================
        self.tool_registry = ToolRegistry()
        self.tool_registry.discover(self)
        
        self.context.add_message({
            "role": "system",
            "content": "You help users check the weather."
        })
    
    # =========================================================================
    # FROM: overview.mdx lines 59-67, executing-tools.mdx lines 22-25
    # SECTION: @function_tool decorator
    # =========================================================================
    @function_tool()
    def get_weather(self, location: str):
        """Get current weather for a location.
        
        Args:
            location: City name, e.g. "San Francisco, CA"
        """
        # Your API call here
        return {"temp": 72, "conditions": "Sunny"}
    
    # =========================================================================
    # FROM: overview.mdx lines 69-106, executing-tools.mdx lines 48-118
    # SECTION: generate_response with tool handling
    # =========================================================================
    async def generate_response(self):
        # ---------------------------------------------------------------------
        # FROM: executing-tools.mdx lines 34-39
        # Pass tool schemas to the LLM
        # ---------------------------------------------------------------------
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True,
            tools=self.tool_registry.get_schemas()  # executing-tools.mdx line 38
        )
        
        # ---------------------------------------------------------------------
        # FROM: executing-tools.mdx lines 59-66
        # Stream response and collect tool calls
        # ---------------------------------------------------------------------
        tool_calls = []
        async for chunk in response:
            if chunk.content:
                yield chunk.content
            if chunk.tool_calls:
                tool_calls.extend(chunk.tool_calls)
        
        # ---------------------------------------------------------------------
        # FROM: executing-tools.mdx lines 83-118
        # Execute tools and feed results back
        # 
        # ⚠️ parallel=True: Tools run concurrently (faster)
        # ⚠️ parallel=False: Tools run sequentially (for dependent tools)
        # 
        # WILL BREAK if parallel=True with dependent tools like:
        #   tool1: get_user_id(username) → returns user_id
        #   tool2: get_orders(user_id)   → needs user_id from tool1
        # In this case, set parallel=False
        # ---------------------------------------------------------------------
        if tool_calls:
            results = await self.tool_registry.execute(
                tool_calls=tool_calls,
                parallel=True  # executing-tools.mdx line 135 - change to False if tools depend on each other
            )
            
            # FROM: executing-tools.mdx lines 88-108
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
            
            # FROM: executing-tools.mdx lines 111-118
            final = await self.llm.chat(messages=self.context.messages, stream=True)
            async for chunk in final:
                if chunk.content:
                    yield chunk.content

# =============================================================================
# END: Documentation code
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
