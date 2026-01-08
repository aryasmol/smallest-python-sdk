"""
Test: Parallel vs Sequential Tool Execution
Purpose: Verify that parallel=True breaks with dependent tools

This test demonstrates:
1. Independent tools work fine with parallel=True
2. Dependent tools BREAK with parallel=True (tool2 runs before tool1 finishes)
3. Dependent tools work correctly with parallel=False

Run: python tests/tools-functions/test_parallel_execution.py
"""

import asyncio
import os
import sys
from pathlib import Path

# Add SDK to path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'smallest-python-sdk-feat-agent-sdk copy'))

from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[2] / '.env')

from smallestai.atoms.agent.tools import ToolRegistry, function_tool
from smallestai.atoms.agent.clients.types import ToolCall

print("=" * 60)
print("TEST: Parallel vs Sequential Tool Execution")
print("=" * 60)

# Shared state to simulate dependencies
shared_state = {"user_id": None}


class MockAgent:
    """Mock agent with dependent tools."""
    
    def __init__(self):
        self.tool_registry = ToolRegistry()
        self.tool_registry.discover(self)
        self.execution_order = []
    
    @function_tool()
    async def get_user_id(self, username: str):
        """Get user ID from username - MUST run first."""
        print(f"  [get_user_id] Looking up user: {username}")
        await asyncio.sleep(0.5)  # Simulate API call
        user_id = f"user_{username}_123"
        shared_state["user_id"] = user_id
        self.execution_order.append("get_user_id")
        print(f"  [get_user_id] Found: {user_id}")
        return {"user_id": user_id}
    
    @function_tool()
    async def get_user_orders(self, user_id: str):
        """Get orders for user - DEPENDS on get_user_id running first."""
        print(f"  [get_user_orders] Getting orders for: {user_id}")
        self.execution_order.append("get_user_orders")
        
        # Check if the user_id was actually set
        if shared_state["user_id"] is None:
            print(f"  [get_user_orders] ⚠️ PROBLEM: user_id not set yet!")
            return {"error": "user_id not available - parallel execution broke dependency"}
        
        await asyncio.sleep(0.3)
        return {"orders": ["order_1", "order_2"]}


async def test_parallel():
    """Test with parallel=True - dependent tools may break."""
    print("\n" + "-" * 60)
    print("TEST 1: parallel=True with dependent tools")
    print("-" * 60)
    
    agent = MockAgent()
    shared_state["user_id"] = None  # Reset
    
    # Simulate LLM calling both tools at once
    tool_calls = [
        ToolCall(id="call_1", name="get_user_id", arguments='{"username": "john"}'),
        ToolCall(id="call_2", name="get_user_orders", arguments='{"user_id": "should_be_from_tool1"}'),
    ]
    
    print("  Executing with parallel=True...")
    results = await agent.tool_registry.execute(tool_calls=tool_calls, parallel=True)
    
    print(f"\n  Execution order: {agent.execution_order}")
    print(f"  Results: {results}")
    
    # Check if both ran at the same time (which would be a problem)
    if agent.execution_order == ["get_user_id", "get_user_orders"]:
        print("  ✓ Happened to work (luck), but not guaranteed")
    else:
        print("  ⚠️ Execution order was NOT sequential - dependent tools may have issues")


async def test_sequential():
    """Test with parallel=False - dependent tools work correctly."""
    print("\n" + "-" * 60)
    print("TEST 2: parallel=False with dependent tools")
    print("-" * 60)
    
    agent = MockAgent()
    shared_state["user_id"] = None  # Reset
    
    tool_calls = [
        ToolCall(id="call_1", name="get_user_id", arguments='{"username": "john"}'),
        ToolCall(id="call_2", name="get_user_orders", arguments='{"user_id": "from_previous_tool"}'),
    ]
    
    print("  Executing with parallel=False...")
    results = await agent.tool_registry.execute(tool_calls=tool_calls, parallel=False)
    
    print(f"\n  Execution order: {agent.execution_order}")
    print(f"  Results: {results}")
    
    if agent.execution_order == ["get_user_id", "get_user_orders"]:
        print("  ✓ Sequential execution - tool1 completed before tool2 started")
    else:
        print("  ✗ Unexpected order")


async def test_independent_parallel():
    """Test with parallel=True - independent tools work fine."""
    print("\n" + "-" * 60)
    print("TEST 3: parallel=True with INDEPENDENT tools (should work)")
    print("-" * 60)
    
    class IndependentAgent:
        def __init__(self):
            self.tool_registry = ToolRegistry()
            self.tool_registry.discover(self)
        
        @function_tool()
        async def get_weather(self, location: str):
            """Independent tool 1."""
            await asyncio.sleep(0.3)
            return {"temp": 72, "location": location}
        
        @function_tool()
        async def get_time(self, timezone: str):
            """Independent tool 2."""
            await asyncio.sleep(0.3)
            return {"time": "12:00", "timezone": timezone}
    
    agent = IndependentAgent()
    
    tool_calls = [
        ToolCall(id="call_1", name="get_weather", arguments='{"location": "NYC"}'),
        ToolCall(id="call_2", name="get_time", arguments='{"timezone": "EST"}'),
    ]
    
    import time
    start = time.time()
    print("  Executing 2 independent tools with parallel=True...")
    results = await agent.tool_registry.execute(tool_calls=tool_calls, parallel=True)
    duration = time.time() - start
    
    print(f"  Results: {results}")
    print(f"  Duration: {duration:.2f}s")
    
    if duration < 0.5:  # Both should run in parallel (~0.3s), not sequential (~0.6s)
        print("  ✓ Parallel execution - faster than sequential!")
    else:
        print("  ✗ Took too long - may not be running in parallel")


async def main():
    await test_parallel()
    await test_sequential()
    await test_independent_parallel()
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print("""
FINDINGS:
- parallel=True runs all tools concurrently (faster for independent tools)
- parallel=False runs tools sequentially (required for dependent tools)

RECOMMENDATION:
- Use parallel=True for independent tools (weather, time, etc.)
- Use parallel=False when tool2 needs result from tool1
""")


if __name__ == "__main__":
    asyncio.run(main())
