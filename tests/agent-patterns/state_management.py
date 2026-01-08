"""
Test: State Management
Documentation: dev/build/agents/agent-patterns/state-management.mdx

This test file validates state management patterns.
Run with: python tests/agent-patterns/state_management.py
Then: smallestai agent chat

Code source mapping:
- Lines 31-51: state-management.mdx lines 20-54 "Session State"
- Lines 53-70: state-management.mdx lines 60-77 "Initial Variables"
- Lines 85-92: state-management.mdx lines 85-97 "Context History"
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


# =============================================================================
# FROM: state-management.mdx lines 20-54
# SECTION: "Session State (Instance Variables)"
# =============================================================================
class DataCollectionAgent(OutputAgentNode):
    def __init__(self):
        super().__init__(name="data-agent")
        self.llm = OpenAIClient(model="gpt-4o-mini")
        
        # Session state
        self.customer_name = None
        self.email = None
        self.phone = None
        self.order_id = None
        
        self.tool_registry = ToolRegistry()
        self.tool_registry.discover(self)
        
        self.context.add_message({
            "role": "system",
            "content": "You are a data collection agent. Ask for customer info."
        })

    # =========================================================================
    # FROM: state-management.mdx lines 60-77
    # SECTION: "Initial Variables"
    # =========================================================================
    async def start(self, init_event, task_manager):
        await super().start(init_event, task_manager)
        
        ctx = init_event.session_context
        
        # Access initial variables
        self.customer_id = ctx.initial_variables.get("customer_id")
        self.account_tier = ctx.initial_variables.get("tier")
        self.language = ctx.initial_variables.get("language", "en")
        
        # Use them to customize behavior
        if self.account_tier == "premium":
            self.context.add_message({
                "role": "system",
                "content": "This is a premium customer. Prioritize their requests."
            })
    # =========================================================================
    # END: state-management.mdx Initial Variables
    # =========================================================================

    @function_tool()
    def save_customer_info(
        self,
        name: str = None,
        email: str = None,
        phone: str = None
    ) -> dict:
        """Save customer information."""
        if name:
            self.customer_name = name
        if email:
            self.email = email
        if phone:
            self.phone = phone
        
        return {"saved": True, "collected": self._get_collected()}
    
    def _get_collected(self) -> dict:
        return {
            "name": self.customer_name,
            "email": self.email,
            "phone": self.phone
        }
    # =========================================================================
    # END: state-management.mdx Session State
    # =========================================================================

    async def generate_response(self):
        # =====================================================================
        # FROM: state-management.mdx lines 85-97
        # SECTION: "Context History"
        # =====================================================================
        # Access full message history
        all_messages = self.context.messages
        
        # Count turns (from docs)
        user_turns = sum(1 for m in all_messages if m["role"] == "user")
        # =====================================================================
        # END: state-management.mdx Context History
        # =====================================================================
        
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
        
        if tool_calls:
            results = await self.tool_registry.execute(
                tool_calls=tool_calls, parallel=True
            )
            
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
            
            final = await self.llm.chat(messages=self.context.messages, stream=True)
            async for chunk in final:
                if chunk.content:
                    yield chunk.content


# Standard AtomsApp setup (not from docs)
async def setup(session: AgentSession):
    agent = DataCollectionAgent()
    session.add_node(agent)
    await session.start()
    await session.wait_until_complete()


if __name__ == "__main__":
    app = AtomsApp(setup_handler=setup)
    app.run()
