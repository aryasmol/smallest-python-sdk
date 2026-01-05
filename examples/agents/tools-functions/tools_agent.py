"""
Tools Example: Weather and Order Agent

This example demonstrates tool definition with:
- Multiple tools with clear docstrings
- Type hints for parameters
- Error handling in tool responses
- Parallel tool execution

Prerequisites:
    pip install smallestai

Environment Variables:
    SMALLEST_API_KEY=your_key
    OPENAI_API_KEY=your_key

Run:
    python tools_agent.py
"""

from smallestai.atoms.agent.server import AtomsApp
from smallestai.atoms.agent.session import AgentSession
from smallestai.atoms.agent.nodes import OutputAgentNode
from smallestai.atoms.agent.clients.openai import OpenAIClient
from smallestai.atoms.agent.tools.decorator import function_tool
from smallestai.atoms.agent.tools.registry import ToolRegistry


class ToolsAgent(OutputAgentNode):
    """Agent with multiple well-defined tools."""

    def __init__(self):
        super().__init__(name="tools-agent")
        
        self.llm = OpenAIClient(model="gpt-4o-mini")
        
        self.tool_registry = ToolRegistry()
        self.tool_registry.discover(self)
        self.tool_schemas = self.tool_registry.get_schemas()
        
        self.context.add_message({
            "role": "system",
            "content": (
                "You are a helpful assistant. "
                "Use the available tools to answer user questions."
            )
        })

    @function_tool()
    def get_weather(self, city: str) -> dict:
        """
        Get the current weather for a city.

        Args:
            city: The city name, for example "Tokyo" or "New York"

        Returns:
            A dictionary with temperature and conditions
        """
        weather_data = {
            "tokyo": {"temp_f": 72, "condition": "Sunny"},
            "new york": {"temp_f": 45, "condition": "Cloudy"},
            "london": {"temp_f": 52, "condition": "Rainy"},
        }
        
        city_lower = city.lower()
        if city_lower in weather_data:
            return weather_data[city_lower]
        return {"error": f"Weather data not available for {city}"}

    @function_tool()
    def get_order_status(self, order_id: str) -> dict:
        """
        Look up the status of a customer order.

        Use this tool when the user asks about an order, shipment, or delivery.

        Args:
            order_id: The order ID in format "ORD-XXXXX"

        Returns:
            Order details including status and estimated arrival
        """
        orders = {
            "ORD-12345": {
                "status": "shipped",
                "carrier": "FedEx",
                "eta": "Tomorrow by 5 PM"
            },
            "ORD-67890": {
                "status": "processing",
                "eta": "Ships in 1-2 days"
            },
        }
        
        if order_id in orders:
            return {"order_id": order_id, **orders[order_id]}
        return {"error": "Order not found", "order_id": order_id}

    @function_tool()
    def calculate_shipping(
        self,
        weight_kg: float,
        destination: str,
        express: bool = False
    ) -> dict:
        """
        Calculate shipping cost for a package.

        Args:
            weight_kg: Package weight in kilograms
            destination: Destination country code (US, UK, JP, etc.)
            express: Whether to use express shipping (default: False)

        Returns:
            Shipping cost and estimated delivery time
        """
        base_rate = 5.0
        per_kg = 2.0
        
        cost = base_rate + (weight_kg * per_kg)
        days = 5
        
        if express:
            cost *= 2
            days = 2
        
        return {
            "cost": f"${cost:.2f}",
            "delivery_days": days,
            "express": express
        }

    async def generate_response(self):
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
    agent = ToolsAgent()
    session.add_node(agent)
    await session.start()
    await session.wait_until_complete()


if __name__ == "__main__":
    app = AtomsApp(setup_handler=setup)
    app.run()
