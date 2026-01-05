"""
Complete Walkthrough Example: Order Assistant Agent

This example creates a voice agent that:
1. Greets users when they connect
2. Answers questions using an LLM
3. Looks up order information using a tool
4. Handles interruptions gracefully

Prerequisites:
    pip install smallestai

Environment Variables:
    SMALLEST_API_KEY=your_smallest_api_key_here
    OPENAI_API_KEY=your_openai_api_key_here

Run:
    python agent.py

Test:
    smallestai agent chat
"""

from smallestai.atoms.agent.server import AtomsApp
from smallestai.atoms.agent.session import AgentSession
from smallestai.atoms.agent.nodes import OutputAgentNode
from smallestai.atoms.agent.clients.openai import OpenAIClient
from smallestai.atoms.agent.tools.decorator import function_tool
from smallestai.atoms.agent.tools.registry import ToolRegistry


class OrderAssistant(OutputAgentNode):
    """A voice agent that helps customers check order status."""

    def __init__(self):
        super().__init__(name="order-assistant")
        
        self.llm = OpenAIClient(model="gpt-4o-mini")
        
        self.tool_registry = ToolRegistry()
        self.tool_registry.discover(self)
        self.tool_schemas = self.tool_registry.get_schemas()
        
        self.context.add_message({
            "role": "system",
            "content": (
                "You are a helpful order assistant for Acme Store. "
                "You help customers check their order status. "
                "Be friendly but concise. "
                "If the customer asks about an order, use the get_order_status tool."
            )
        })

    @function_tool()
    def get_order_status(self, order_id: str) -> dict:
        """
        Look up the status of a customer order.

        Args:
            order_id: The order ID to look up, for example "ORD-12345"

        Returns:
            A dictionary with order status information
        """
        orders = {
            "ORD-12345": {"status": "shipped", "eta": "Tomorrow"},
            "ORD-67890": {"status": "processing", "eta": "3-5 days"},
        }
        
        if order_id in orders:
            return orders[order_id]
        return {"status": "not_found", "message": "Order not found"}

    async def generate_response(self):
        """Generate a response, handling tool calls if needed."""
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True,
            tools=self.tool_schemas
        )
        
        tool_calls = []
        
        async for chunk in response:
            if chunk.content:
                yield chunk.content
            if chunk.tool_calls:
                tool_calls.extend(chunk.tool_calls)
        
        if tool_calls:
            results = await self.tool_registry.execute(tool_calls, parallel=True)
            self.context.add_tool_results(results)
            
            followup = await self.llm.chat(
                messages=self.context.messages,
                stream=True
            )
            
            async for chunk in followup:
                if chunk.content:
                    yield chunk.content


async def setup(session: AgentSession):
    """Configure a new session when a user connects."""
    agent = OrderAssistant()
    session.add_node(agent)
    await session.start()
    await session.wait_until_complete()


if __name__ == "__main__":
    app = AtomsApp(setup_handler=setup)
    app.run()
