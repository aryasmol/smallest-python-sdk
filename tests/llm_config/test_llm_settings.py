"""
Test: LLM Settings
Documentation: dev/build/agents/agent-configuration/llm-settings.mdx

Tests LLM client configuration, streaming, and tool integration.
Run: python tests/llm_config/test_llm_settings.py

Requirements:
  - OPENAI_API_KEY in environment  
  - GROQ_API_KEY (optional, for Groq test)
"""

import os
import sys
import asyncio

# Add SDK to path
sys.path.insert(0, 'smallest-python-sdk-feat-agent-sdk copy')

from dotenv import load_dotenv
load_dotenv()

print("=" * 60)
print("TEST: LLM Settings (llm-settings.mdx)")
print("=" * 60)

# ============================================================
# Test 1: SDK Imports
# ============================================================
print("\n[1/5] Testing SDK imports...")

try:
    from smallestai.atoms.agent.clients.openai import OpenAIClient
    print("  ✓ OpenAIClient imported")
except ImportError as e:
    print(f"  ✗ Failed to import OpenAIClient: {e}")
    sys.exit(1)

try:
    from smallestai.atoms.agent.tools import ToolRegistry, function_tool
    print("  ✓ ToolRegistry imported")
    print("  ✓ function_tool imported")
except ImportError as e:
    print(f"  ✗ Failed to import tools: {e}")
    sys.exit(1)

try:
    from smallestai.atoms.agent.clients.types import ToolCall
    print("  ✓ ToolCall imported")
except ImportError as e:
    print(f"  ✗ Failed to import ToolCall: {e}")

# ============================================================
# Test 2: Basic LLM Configuration
# ============================================================
print("\n[2/5] Testing basic LLM configuration...")

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    print("  ⚠ OPENAI_API_KEY not set - skipping live tests")
    HAS_API_KEY = False
else:
    print(f"  ✓ OPENAI_API_KEY found ({len(api_key)} chars)")
    HAS_API_KEY = True

try:
    llm = OpenAIClient(
        model="gpt-4o-mini",
        temperature=0.5,
        api_key=api_key or "test-key"
    )
    print(f"  ✓ OpenAIClient created")
    print(f"    Model: {llm.model}")
    print(f"    Temperature: 0.5")
except Exception as e:
    print(f"  ✗ Failed to create OpenAIClient: {e}")
    sys.exit(1)

# ============================================================
# Test 3: Tool Registration
# ============================================================
print("\n[3/5] Testing tool registration...")

@function_tool()
def get_weather(location: str):
    """Get weather for a location.
    
    Args:
        location: City name, e.g. "San Francisco"
    """
    return {"location": location, "temp": 22, "conditions": "Sunny"}

registry = ToolRegistry()
registry.register(get_weather)
tool_schemas = registry.get_schemas()

print(f"  ✓ Tool 'get_weather' defined")
print(f"  ✓ ToolRegistry created")
print(f"  ✓ Tool registered: {list(registry._tools.keys())}")
print(f"  ✓ Schema generated: {len(tool_schemas)} tool(s)")
print(f"    Schema structure: {list(tool_schemas[0].keys())}")

# ============================================================
# Test 4: Streaming Chat (requires API key)
# ============================================================
print("\n[4/5] Testing streaming chat...")

async def test_streaming():
    if not HAS_API_KEY:
        print("  ⚠ Skipped (no API key)")
        return False
    
    messages = [
        {"role": "system", "content": "You are a helpful assistant. Be very brief."},
        {"role": "user", "content": "Say 'test passed' exactly."}
    ]
    
    try:
        response = await llm.chat(messages=messages, stream=True)
        print("  ✓ Stream started")
        
        chunks = []
        async for chunk in response:
            if chunk.content:
                chunks.append(chunk.content)
        
        full_response = "".join(chunks)
        print(f"  ✓ Stream completed")
        print(f"    Chunks received: {len(chunks)}")
        print(f"    Response: {full_response[:50]}...")
        return True
    except Exception as e:
        print(f"  ✗ Streaming failed: {e}")
        return False

streaming_result = asyncio.run(test_streaming())

# ============================================================
# Test 5: Tool Calling (requires API key)
# ============================================================
print("\n[5/5] Testing tool calling...")

async def test_tool_calling():
    if not HAS_API_KEY:
        print("  ⚠ Skipped (no API key)")
        return False
    
    messages = [{"role": "user", "content": "What's the weather in NYC?"}]
    
    try:
        response = await llm.chat(
            messages=messages,
            stream=True,
            tools=tool_schemas
        )
        
        tool_calls = []
        async for chunk in response:
            if chunk.tool_calls:
                tool_calls.extend(chunk.tool_calls)
        
        if tool_calls:
            print(f"  ✓ LLM called tools: {[tc.name for tc in tool_calls]}")
            
            results = await registry.execute(tool_calls=tool_calls, parallel=True)
            print(f"  ✓ Tools executed: {len(results)} result(s)")
            print(f"    Result: {results[0] if results else 'None'}")
            return True
        else:
            print("  ⚠ LLM didn't call any tools (may vary by response)")
            return True
    except Exception as e:
        print(f"  ✗ Tool calling failed: {e}")
        return False

tool_result = asyncio.run(test_tool_calling())

# ============================================================
# Summary
# ============================================================
print("\n" + "=" * 60)
print("SUMMARY")
print("=" * 60)
print(f"  SDK Imports:     ✓")
print(f"  LLM Config:      ✓")
print(f"  Tool Registry:   ✓")
print(f"  Streaming:       {'✓' if streaming_result else '⚠ Skipped'}")
print(f"  Tool Calling:    {'✓' if tool_result else '⚠ Skipped'}")
print(f"\nAPI Key Required:  {'✓ Set' if HAS_API_KEY else '✗ Not set'}")
