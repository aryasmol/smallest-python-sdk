"""
Test file to verify patterns code examples work with the SDK.
Tests imports and basic class structure.
"""
import os
import sys

# Add SDK to path
sys.path.insert(0, "/Users/kolosus/Downloads/waves-docs-main 3/smallest-python-sdk-feat-agent-sdk copy")

from dotenv import load_dotenv
load_dotenv("/Users/kolosus/Downloads/waves-docs-main 3/.env")

print("=" * 60)
print("TESTING PATTERNS CODE EXAMPLES")
print("=" * 60)

# Test 1: Basic imports from patterns
print("\n1. Testing imports from patterns code...")
try:
    from smallestai.atoms.agent.nodes import OutputAgentNode
    print("   ✅ OutputAgentNode import works")
except ImportError as e:
    print(f"   ❌ OutputAgentNode: {e}")

try:
    from smallestai.atoms.agent.clients.openai import OpenAIClient
    print("   ✅ OpenAIClient import works")
except ImportError as e:
    print(f"   ❌ OpenAIClient: {e}")

try:
    from smallestai.atoms.agent.tools import ToolRegistry, function_tool
    print("   ✅ ToolRegistry, function_tool import works")
except ImportError as e:
    print(f"   ❌ ToolRegistry/function_tool: {e}")

try:
    from smallestai.atoms.agent.server import AtomsApp
    print("   ✅ AtomsApp import works")
except ImportError as e:
    print(f"   ❌ AtomsApp: {e}")

try:
    from smallestai.atoms.agent.session import AgentSession
    print("   ✅ AgentSession import works")
except ImportError as e:
    print(f"   ❌ AgentSession: {e}")

# Test 2: Class structure from streaming.mdx
print("\n2. Testing streaming pattern class structure...")
try:
    class StreamingAgent(OutputAgentNode):
        def __init__(self):
            super().__init__(name="streaming-test")
            self.llm = OpenAIClient(
                model="gpt-4o-mini",
                api_key=os.getenv("OPENAI_API_KEY")
            )
        
        async def generate_response(self):
            response = await self.llm.chat(
                messages=self.context.messages,
                stream=True
            )
            async for chunk in response:
                if chunk.content:
                    yield chunk.content
    
    agent = StreamingAgent()
    print(f"   ✅ StreamingAgent created: {agent.name}")
    print(f"   ✅ Has context: {hasattr(agent, 'context')}")
    print(f"   ✅ Has LLM: {hasattr(agent, 'llm')}")
except Exception as e:
    print(f"   ❌ StreamingAgent: {e}")

# Test 3: State management pattern
print("\n3. Testing state-management pattern class structure...")
try:
    class DataCollectionAgent(OutputAgentNode):
        def __init__(self):
            super().__init__(name="data-agent")
            self.customer_name = None
            self.email = None
            self.phone = None
            self.tool_registry = ToolRegistry()
            self.tool_registry.discover(self)
        
        @function_tool()
        def save_customer_info(self, name: str = None, email: str = None) -> dict:
            """Save customer information."""
            if name:
                self.customer_name = name
            if email:
                self.email = email
            return {"saved": True}
        
        async def generate_response(self):
            yield "Hello, I'm collecting your info."
    
    agent = DataCollectionAgent()
    print(f"   ✅ DataCollectionAgent created: {agent.name}")
    print(f"   ✅ Has state vars: customer_name={agent.customer_name}")
    print(f"   ✅ Tool registry has tools: {len(agent.tool_registry.get_schemas())} tools")
except Exception as e:
    print(f"   ❌ DataCollectionAgent: {e}")

# Test 4: Tool calling pattern
print("\n4. Testing tool calling pattern...")
try:
    class ToolAgent(OutputAgentNode):
        def __init__(self):
            super().__init__(name="tool-agent")
            self.llm = OpenAIClient(model="gpt-4o-mini")
            self.tool_registry = ToolRegistry()
            self.tool_registry.discover(self)
        
        @function_tool()
        def get_weather(self, location: str) -> dict:
            """Get current weather for a location.
            
            Args:
                location: City name, e.g. "San Francisco, CA"
            """
            return {"temp": 72, "conditions": "Sunny"}
        
        async def generate_response(self):
            yield "Checking weather..."
    
    agent = ToolAgent()
    schemas = agent.tool_registry.get_schemas()
    print(f"   ✅ ToolAgent created: {agent.name}")
    print(f"   ✅ Tool schemas generated: {len(schemas)} tool(s)")
    if schemas:
        print(f"   ✅ First tool: {schemas[0].get('function', {}).get('name', 'unknown')}")
except Exception as e:
    print(f"   ❌ ToolAgent: {e}")

# Test 5: Test AtomsApp setup pattern
print("\n5. Testing AtomsApp setup pattern...")
try:
    async def on_start(session):
        session.add_node(StreamingAgent())
        await session.start()
    
    app = AtomsApp(setup_handler=on_start)
    print(f"   ✅ AtomsApp created successfully")
except Exception as e:
    print(f"   ❌ AtomsApp: {e}")

print("\n" + "=" * 60)
print("VERIFICATION COMPLETE")
print("=" * 60)
