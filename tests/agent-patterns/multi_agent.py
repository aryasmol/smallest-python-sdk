"""
Test: Multi-Agent Orchestration (Router Pattern)
Documentation: dev/build/agents/agent-patterns/multi-agent-orchestration.mdx

Demonstrates routing between specialist agents.
Run with: python tests/agent-patterns/multi_agent.py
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


class SalesAgent(OutputAgentNode):
    """Specialist agent for sales inquiries."""

    def __init__(self):
        super().__init__(name="sales-agent")
        self.llm = OpenAIClient(
            model="gpt-4o-mini",
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        self.context.add_message({
            "role": "system",
            "content": "You are a sales specialist. Help with pricing, plans, and purchasing. "
                       "Be enthusiastic but not pushy."
        })

    async def generate_response(self):
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True
        )
        async for chunk in response:
            if chunk.content:
                yield chunk.content


class SupportAgent(OutputAgentNode):
    """Specialist agent for technical support."""

    def __init__(self):
        super().__init__(name="support-agent")
        self.llm = OpenAIClient(
            model="gpt-4o-mini",
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        self.context.add_message({
            "role": "system",
            "content": "You are a technical support specialist. Help troubleshoot issues. "
                       "Ask clarifying questions when needed."
        })

    async def generate_response(self):
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True
        )
        async for chunk in response:
            if chunk.content:
                yield chunk.content


class RouterAgent(OutputAgentNode):
    """Router that directs requests to specialist agents."""

    def __init__(self):
        super().__init__(name="router-agent")
        self.llm = OpenAIClient(
            model="gpt-4o-mini",
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        self.tool_registry = ToolRegistry()
        self.tool_registry.discover(self)
        
        self.context.add_message({
            "role": "system",
            "content": "You are a router. Analyze user requests and route to the appropriate department. "
                       "Use route_to_sales for pricing/purchasing, route_to_support for technical issues."
        })

    @function_tool()
    def route_to_sales(self, reason: str):
        """Route the user to the sales team.
        
        Args:
            reason: Why this request should go to sales
        """
        return {"routed": True, "department": "sales", "reason": reason}

    @function_tool()
    def route_to_support(self, reason: str):
        """Route the user to technical support.
        
        Args:
            reason: Why this request should go to support
        """
        return {"routed": True, "department": "support", "reason": reason}

    async def generate_response(self):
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
            
            # Routing happens through tool results
            for tc, result in zip(tool_calls, results):
                if hasattr(result, 'get') and result.get('department'):
                    dept = result['department']
                    yield f"\nRouting you to {dept}..."
            
            final = await self.llm.chat(
                messages=self.context.messages, stream=True
            )
            async for chunk in final:
                if chunk.content:
                    yield chunk.content


async def setup(session: AgentSession):
    """Set up multi-agent session with router."""
    # In a real setup, you'd use session.add_edge() to connect nodes
    # For this demo, we just use the router
    router = RouterAgent()
    session.add_node(router)
    await session.start()
    await session.wait_until_complete()


if __name__ == "__main__":
    app = AtomsApp(setup_handler=setup)
    app.run()
