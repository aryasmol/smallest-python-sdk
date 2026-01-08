"""
Test: Multi-Agent Orchestration
Documentation: dev/build/agents/agent-patterns/multi-agent-orchestration.mdx

This test file validates multi-agent routing patterns.
Run with: python tests/agent-patterns/multi_agent.py
Then: smallestai agent chat

Code source mapping:
- Lines 28-65: multi-agent-orchestration.mdx lines 38-86 "The Router Pattern"
- Lines 68-85: multi-agent-orchestration.mdx lines 90-111 "Setting Up the Graph"
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
root = Path(__file__).resolve().parents[2]
load_dotenv(root / ".env")

from smallestai.atoms.agent.nodes import Node, OutputAgentNode
from smallestai.atoms.agent.clients.openai import OpenAIClient
from smallestai.atoms.agent.server import AtomsApp
from smallestai.atoms.agent.session import AgentSession


# =============================================================================
# FROM: multi-agent-orchestration.mdx lines 38-86
# SECTION: "The Router Pattern"
# =============================================================================
class RouterNode(Node):
    """Routes conversations to the appropriate specialist."""
    
    def __init__(self, sales_agent, support_agent, billing_agent):
        super().__init__(name="router")
        self.sales = sales_agent
        self.support = support_agent
        self.billing = billing_agent

    async def process_event(self, event):
        # Simple keyword-based routing
        if hasattr(event, "content"):
            content = event.content.lower()
            
            if any(word in content for word in ["buy", "price", "demo"]):
                event.metadata["route"] = "sales"
            elif any(word in content for word in ["broken", "help", "issue"]):
                event.metadata["route"] = "support"
            elif any(word in content for word in ["invoice", "payment", "bill"]):
                event.metadata["route"] = "billing"
            else:
                event.metadata["route"] = "support"  # Default
        
        await self.send_event(event)


class SalesAgent(OutputAgentNode):
    """Handles sales inquiries."""
    
    def __init__(self):
        super().__init__(name="sales-agent")
        self.llm = OpenAIClient(model="gpt-4o-mini")
        self.context.add_message({
            "role": "system",
            "content": "You are a sales agent. Help with pricing and demos."
        })
    
    async def process_event(self, event):
        if event.metadata.get("route") == "sales":
            await super().process_event(event)
        else:
            await self.send_event(event)
    
    async def generate_response(self):
        response = await self.llm.chat(
            messages=self.context.messages, stream=True
        )
        async for chunk in response:
            if chunk.content:
                yield chunk.content


class SupportAgent(OutputAgentNode):
    """Handles support requests."""
    
    def __init__(self):
        super().__init__(name="support-agent")
        self.llm = OpenAIClient(model="gpt-4o-mini")
        self.context.add_message({
            "role": "system",
            "content": "You are a support agent. Help with issues."
        })
    
    async def process_event(self, event):
        if event.metadata.get("route") == "support":
            await super().process_event(event)
        else:
            await self.send_event(event)
    
    async def generate_response(self):
        response = await self.llm.chat(
            messages=self.context.messages, stream=True
        )
        async for chunk in response:
            if chunk.content:
                yield chunk.content


class BillingAgent(OutputAgentNode):
    """Handles billing inquiries."""
    
    def __init__(self):
        super().__init__(name="billing-agent")
        self.llm = OpenAIClient(model="gpt-4o-mini")
        self.context.add_message({
            "role": "system",
            "content": "You are a billing agent. Help with invoices."
        })
    
    async def process_event(self, event):
        if event.metadata.get("route") == "billing":
            await super().process_event(event)
        else:
            await self.send_event(event)
    
    async def generate_response(self):
        response = await self.llm.chat(
            messages=self.context.messages, stream=True
        )
        async for chunk in response:
            if chunk.content:
                yield chunk.content
# =============================================================================
# END: multi-agent-orchestration.mdx The Router Pattern
# =============================================================================


# =============================================================================
# FROM: multi-agent-orchestration.mdx lines 90-111
# SECTION: "Setting Up the Graph"
# =============================================================================
async def setup(session: AgentSession):
    # Create agents
    sales = SalesAgent()
    support = SupportAgent()
    billing = BillingAgent()
    router = RouterNode(sales, support, billing)
    
    # Add to session
    session.add_node(router)
    session.add_node(sales)
    session.add_node(support)
    session.add_node(billing)
    
    # Connect the graph
    session.add_edge(router, sales)
    session.add_edge(router, support)
    session.add_edge(router, billing)
    
    await session.start()
    await session.wait_until_complete()
# =============================================================================
# END: multi-agent-orchestration.mdx Setting Up the Graph
# =============================================================================


if __name__ == "__main__":
    app = AtomsApp(setup_handler=setup)
    app.run()
