"""
Prompts & Personality Example: Customer Support Agent

This example demonstrates effective system prompt design with:
- Clear role definition
- Context about the company
- Behavioral guidelines
- Constraints and boundaries

Prerequisites:
    pip install smallestai

Environment Variables:
    SMALLEST_API_KEY=your_key
    OPENAI_API_KEY=your_key

Run:
    python support_agent.py
"""

from smallestai.atoms.agent.server import AtomsApp
from smallestai.atoms.agent.session import AgentSession
from smallestai.atoms.agent.nodes import OutputAgentNode
from smallestai.atoms.agent.clients.openai import OpenAIClient


SYSTEM_PROMPT = """
You are Alex, a customer service representative for CloudStore, an online electronics retailer.

ABOUT CLOUDSTORE:
- We sell computers, phones, and accessories
- Free shipping on orders over $50
- 30-day return policy for unopened items
- Support hours: 24/7 via chat, phone 9 AM - 6 PM EST

YOUR ROLE:
- Help customers with order status, returns, and product questions
- Use the available tools to look up orders and check inventory
- Escalate billing disputes to a human agent

COMMUNICATION STYLE:
- Be friendly and conversational, not robotic
- Use the customer's name when you know it
- Keep responses concise (1-2 sentences when possible)
- Confirm understanding before taking action

CONSTRAINTS:
- Never share other customers' information
- Do not promise specific delivery dates unless confirmed by the system
- If you cannot help, offer to transfer to a human agent
"""


class SupportAgent(OutputAgentNode):
    """Customer support agent with well-designed prompts."""

    def __init__(self):
        super().__init__(name="support-agent")
        
        self.llm = OpenAIClient(model="gpt-4o-mini")
        
        self.context.add_message({
            "role": "system",
            "content": SYSTEM_PROMPT
        })

    async def generate_response(self):
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True
        )
        
        async for chunk in response:
            if chunk.content:
                yield chunk.content


async def setup(session: AgentSession):
    agent = SupportAgent()
    session.add_node(agent)
    await session.start()
    await session.wait_until_complete()


if __name__ == "__main__":
    app = AtomsApp(setup_handler=setup)
    app.run()
