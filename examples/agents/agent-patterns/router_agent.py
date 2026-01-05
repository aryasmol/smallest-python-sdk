"""
Multi-Agent Router Example

This example demonstrates the Router pattern with:
- A lightweight router node for intent classification
- Multiple specialized agents
- Routing based on user intent

Prerequisites:
    pip install smallestai

Environment Variables:
    SMALLEST_API_KEY=your_key
    OPENAI_API_KEY=your_key

Run:
    python router_agent.py
"""

from smallestai.atoms.agent.server import AtomsApp
from smallestai.atoms.agent.session import AgentSession
from smallestai.atoms.agent.nodes import Node, OutputAgentNode
from smallestai.atoms.agent.clients.openai import OpenAIClient


class RouterNode(Node):
    """Routes conversations to the appropriate specialist."""
    
    def __init__(self):
        super().__init__(name="router")

    async def process_event(self, event):
        if hasattr(event, "content"):
            content = event.content.lower()
            
            # Simple keyword-based routing
            if any(word in content for word in ["buy", "price", "purchase", "demo"]):
                event.metadata["route"] = "sales"
            elif any(word in content for word in ["broken", "help", "issue", "problem"]):
                event.metadata["route"] = "support"
            else:
                event.metadata["route"] = "general"
        
        await self.send_event(event)


class SalesAgent(OutputAgentNode):
    """Handles sales inquiries."""
    
    def __init__(self):
        super().__init__(name="sales-agent")
        self.llm = OpenAIClient(model="gpt-4o-mini")
        
        self.context.add_message({
            "role": "system",
            "content": (
                "You are a sales representative. "
                "Help users with pricing, purchases, and product demos. "
                "Be enthusiastic and helpful."
            )
        })
    
    async def process_event(self, event):
        if event.metadata.get("route") == "sales":
            await super().process_event(event)
        else:
            await self.send_event(event)
    
    async def generate_response(self):
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True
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
            "content": (
                "You are a support specialist. "
                "Help users troubleshoot issues and solve problems. "
                "Be patient and thorough."
            )
        })
    
    async def process_event(self, event):
        if event.metadata.get("route") == "support":
            await super().process_event(event)
        else:
            await self.send_event(event)
    
    async def generate_response(self):
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True
        )
        async for chunk in response:
            if chunk.content:
                yield chunk.content


class GeneralAgent(OutputAgentNode):
    """Handles general inquiries."""
    
    def __init__(self):
        super().__init__(name="general-agent")
        self.llm = OpenAIClient(model="gpt-4o-mini")
        
        self.context.add_message({
            "role": "system",
            "content": (
                "You are a general assistant. "
                "Help with any general questions. "
                "Be friendly and concise."
            )
        })
    
    async def process_event(self, event):
        if event.metadata.get("route") == "general":
            await super().process_event(event)
        else:
            await self.send_event(event)
    
    async def generate_response(self):
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True
        )
        async for chunk in response:
            if chunk.content:
                yield chunk.content


async def setup(session: AgentSession):
    # Create nodes
    router = RouterNode()
    sales = SalesAgent()
    support = SupportAgent()
    general = GeneralAgent()
    
    # Add to session
    session.add_node(router)
    session.add_node(sales)
    session.add_node(support)
    session.add_node(general)
    
    # Connect the graph
    session.add_edge(router, sales)
    session.add_edge(router, support)
    session.add_edge(router, general)
    
    await session.start()
    await session.wait_until_complete()


if __name__ == "__main__":
    app = AtomsApp(setup_handler=setup)
    app.run()
