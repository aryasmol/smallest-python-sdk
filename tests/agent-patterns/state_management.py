"""
Test: State Management
Documentation: dev/build/agents/agent-patterns/state-management.mdx

Demonstrates session state, context history, and turn counting.
Run with: python tests/agent-patterns/state_management.py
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
from smallestai.atoms.agent.tools import ToolRegistry, function_tool
from smallestai.atoms.agent.events import SDKSystemInitEvent
from smallestai.atoms.agent.server import AtomsApp
from smallestai.atoms.agent.session import AgentSession
from smallestai.atoms.agent.task_manager import TaskManager


class StatefulAgent(OutputAgentNode):
    """Agent that demonstrates state management patterns."""

    def __init__(self):
        super().__init__(name="stateful-agent")
        self.llm = OpenAIClient(
            model="gpt-4o-mini",
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        # Session state (persists across turns)
        self.turn_count = 0
        self.user_name = None
        self.collected_data = {}
        
        # Initialize tools
        self.tool_registry = ToolRegistry()
        self.tool_registry.discover(self)
        
        self.context.add_message({
            "role": "system",
            "content": "You are a helpful assistant. Ask for the user's name if not known. "
                       "Keep track of what they've told you."
        })

    async def start(self, init_event: SDKSystemInitEvent, task_manager: TaskManager):
        """Called when session starts - access initial variables here."""
        await super().start(init_event, task_manager)
        
        # Access initial variables from platform
        if hasattr(init_event, 'session_context'):
            initial_vars = getattr(init_event.session_context, 'initial_variables', {})
            self.user_name = initial_vars.get('customer_name')
            if self.user_name:
                self.context.add_message({
                    "role": "system",
                    "content": f"The customer's name is {self.user_name}."
                })

    @function_tool()
    def save_user_info(self, field: str, value: str):
        """Save information about the user.
        
        Args:
            field: The type of information (name, email, preference, etc.)
            value: The value to save
        """
        self.collected_data[field] = value
        if field == "name":
            self.user_name = value
        return {"saved": True, "field": field, "value": value}

    @function_tool()
    def get_user_info(self, field: str):
        """Get previously saved information about the user.
        
        Args:
            field: The type of information to retrieve
        """
        if field in self.collected_data:
            return {"found": True, "field": field, "value": self.collected_data[field]}
        return {"found": False, "field": field}

    async def generate_response(self):
        """Generate response with state awareness."""
        self.turn_count += 1
        
        # Access conversation history
        user_messages = [m for m in self.context.messages if m["role"] == "user"]
        
        # Example: Add context about the turn
        if self.turn_count == 1:
            yield "Hello! "
        elif self.turn_count > 5:
            yield "We've been chatting for a while! "
        
        # Generate LLM response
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
        
        # Handle tool calls if any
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
                    ],
                },
                *[
                    {"role": "tool", "tool_call_id": tc.id, "content": str(result)}
                    for tc, result in zip(tool_calls, results)
                ],
            ])
            
            final_response = await self.llm.chat(
                messages=self.context.messages, stream=True
            )
            async for chunk in final_response:
                if chunk.content:
                    yield chunk.content


async def setup(session: AgentSession):
    """Set up the agent session."""
    agent = StatefulAgent()
    session.add_node(agent)
    await session.start()
    await session.wait_until_complete()


if __name__ == "__main__":
    app = AtomsApp(setup_handler=setup)
    app.run()
