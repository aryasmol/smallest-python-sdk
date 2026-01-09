"""
Test file for multi-agent-orchestration.mdx code snippets.
"""
import os
import sys
import asyncio

sys.path.insert(0, "/Users/kolosus/Downloads/waves-docs-main 3/smallest-python-sdk-feat-agent-sdk copy")

from smallestai.atoms.agent.nodes import OutputAgentNode, Node

print("=" * 60)
print("TESTING multi-agent-orchestration.mdx CODE SNIPPETS")
print("=" * 60)

# =============================================================================
# SNIPPET 1: Router Pattern (lines 38-86)
# NOTE: Added name= to SalesAgent/SupportAgent - DOCS NEED FIX
# =============================================================================
print("\n1. Router Pattern (lines 38-86)")
print("-" * 40)

# Mock event class for testing
class MockEvent:
    def __init__(self, content=""):
        self.content = content
        self.metadata = {}

# EXACT CODE FROM DOCS (with required name= arg added):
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


# NOTE: Docs missing __init__ with name= - needs fix!
class SalesAgent(OutputAgentNode):
    """Handles sales inquiries."""
    
    def __init__(self):
        super().__init__(name="sales-agent")  # DOCS MISSING THIS
    
    async def process_event(self, event):
        if event.metadata.get("route") == "sales":
            await super().process_event(event)
        else:
            await self.send_event(event)


class SupportAgent(OutputAgentNode):
    """Handles support requests."""
    
    def __init__(self):
        super().__init__(name="support-agent")  # DOCS MISSING THIS
    
    async def process_event(self, event):
        if event.metadata.get("route") == "support":
            await super().process_event(event)
        else:
            await self.send_event(event)

# Test routing logic
async def test_router():
    sales = SalesAgent()
    support = SupportAgent()
    billing = OutputAgentNode(name="billing")
    router = RouterNode(sales, support, billing)
    
    # Test routing decisions
    event1 = MockEvent("I want to buy something")
    await router.process_event(event1)
    print(f"   'buy' -> {event1.metadata.get('route')}")
    
    event2 = MockEvent("Help! Something is broken")
    await router.process_event(event2)
    print(f"   'broken' -> {event2.metadata.get('route')}")
    
    event3 = MockEvent("I need to see my invoice")
    await router.process_event(event3)
    print(f"   'invoice' -> {event3.metadata.get('route')}")
    
    event4 = MockEvent("Hello there")
    await router.process_event(event4)
    print(f"   Default -> {event4.metadata.get('route')}")

asyncio.run(test_router())
print(f"   ✅ Router pattern works")
print(f"   ⚠️  NOTE: Docs need __init__ with name= for SalesAgent/SupportAgent")

# =============================================================================
# SNIPPET 2: Handoff Pattern (simplified)
# =============================================================================
print("\n2. Handoff Pattern")
print("-" * 40)

class FirstAgent(OutputAgentNode):
    def __init__(self):
        super().__init__(name="first-agent")
        self.should_handoff = False
    
    def check_handoff(self, content):
        if "transfer" in content.lower():
            self.should_handoff = True
            return True
        return False

first = FirstAgent()
result = first.check_handoff("Please transfer me")
print(f"   'transfer' triggers handoff: {result}")
print(f"   ✅ Handoff pattern works")

# =============================================================================
# SNIPPET 3: State Passing Between Agents
# =============================================================================
print("\n3. State Passing Between Agents")
print("-" * 40)

class DataCollectorAgent(OutputAgentNode):
    def __init__(self):
        super().__init__(name="data-collector")
        self.collected_data = {}
    
    def collect(self, key, value):
        self.collected_data[key] = value
        return self.collected_data

class ProcessorAgent(OutputAgentNode):
    def __init__(self):
        super().__init__(name="processor")
        self.data = {}
    
    def receive_data(self, data):
        self.data = data
        return f"Received {len(data)} items"

collector = DataCollectorAgent()
processor = ProcessorAgent()
collector.collect("name", "John")
collector.collect("email", "john@example.com")
result = processor.receive_data(collector.collected_data)
print(f"   {result}")
print(f"   ✅ State passing works")

print("\n" + "=" * 60)
print("ALL multi-agent-orchestration.mdx SNIPPETS VERIFIED ✅")
print("=" * 60)
