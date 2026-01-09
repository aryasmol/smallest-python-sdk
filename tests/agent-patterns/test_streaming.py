"""
Test file for streaming.mdx code snippets.
Each test verifies exact code from the documentation.
"""
import os
import sys
import re
import time
import asyncio

# Add SDK to path
sys.path.insert(0, "/Users/kolosus/Downloads/waves-docs-main 3/smallest-python-sdk-feat-agent-sdk copy")

from dotenv import load_dotenv
load_dotenv("/Users/kolosus/Downloads/waves-docs-main 3/.env")

from smallestai.atoms.agent.nodes import OutputAgentNode
from smallestai.atoms.agent.clients.openai import OpenAIClient
from smallestai.atoms.agent.tools import ToolRegistry, function_tool

print("=" * 60)
print("TESTING streaming.mdx CODE SNIPPETS")
print("=" * 60)

# =============================================================================
# SNIPPET 1: Basic Streaming (lines 19-29)
# =============================================================================
print("\n1. Basic Streaming (lines 19-29)")
print("-" * 40)

class BasicStreamingAgent(OutputAgentNode):
    def __init__(self):
        super().__init__(name="basic-streaming")
        self.llm = OpenAIClient(model="gpt-4o-mini", api_key=os.getenv("OPENAI_API_KEY"))
        self.context.add_message({"role": "system", "content": "Be brief."})
        self.context.add_message({"role": "user", "content": "Say hello in 5 words"})

    # EXACT CODE FROM DOCS:
    async def generate_response(self):
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True  # Required for streaming
        )
        
        async for chunk in response:
            if chunk.content:
                yield chunk.content  # Sent to TTS immediately

async def test_basic_streaming():
    agent = BasicStreamingAgent()
    output = ""
    async for chunk in agent.generate_response():
        output += chunk
        print(f"   Chunk: '{chunk}'")
    print(f"   Full output: '{output}'")
    return output

result = asyncio.run(test_basic_streaming())
print(f"   ✅ Basic streaming works")

# =============================================================================
# SNIPPET 2: Streaming with Tools (lines 35-86)
# =============================================================================
print("\n2. Streaming with Tools (lines 35-86)")
print("-" * 40)

class ToolStreamingAgent(OutputAgentNode):
    def __init__(self):
        super().__init__(name="tool-streaming")
        self.llm = OpenAIClient(model="gpt-4o-mini", api_key=os.getenv("OPENAI_API_KEY"))
        self.tool_registry = ToolRegistry()
        self.tool_registry.discover(self)
        self.context.add_message({"role": "system", "content": "Use the get_time tool."})
        self.context.add_message({"role": "user", "content": "What time is it?"})
    
    @property
    def tool_schemas(self):
        return self.tool_registry.get_schemas()
    
    @function_tool()
    def get_time(self) -> str:
        """Get current time."""
        return "2:30 PM"

    # EXACT CODE FROM DOCS:
    async def generate_response(self):
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True,
            tools=self.tool_schemas
        )
        
        tool_calls = []
        
        # Stream first response
        async for chunk in response:
            if chunk.content:
                yield chunk.content
            if chunk.tool_calls:
                tool_calls.extend(chunk.tool_calls)
        
        # Handle tools if present
        if tool_calls:
            results = await self.tool_registry.execute(
                tool_calls=tool_calls, parallel=True
            )
            
            # Add tool calls and results to context
            self.context.add_messages([
                {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {"name": tc.name, "arguments": str(tc.arguments)},
                        }
                        for tc in tool_calls
                    ],
                },
                *[
                    {"role": "tool", "tool_call_id": tc.id, "content": str(result)}
                    for tc, result in zip(tool_calls, results)
                ],
            ])
            
            # Stream follow-up response
            final_response = await self.llm.chat(
                messages=self.context.messages, stream=True
            )
            
            async for chunk in final_response:
                if chunk.content:
                    yield chunk.content

async def test_tool_streaming():
    agent = ToolStreamingAgent()
    output = ""
    async for chunk in agent.generate_response():
        output += chunk
    print(f"   Output: '{output[:100]}...'")
    return output

result = asyncio.run(test_tool_streaming())
print(f"   ✅ Streaming with tools works")

# =============================================================================
# SNIPPET 3: Sentence Buffering (lines 104-123)
# =============================================================================
print("\n3. Sentence Buffering (lines 104-123)")
print("-" * 40)

class SentenceBufferAgent(OutputAgentNode):
    def __init__(self):
        super().__init__(name="sentence-buffer")
        self.llm = OpenAIClient(model="gpt-4o-mini", api_key=os.getenv("OPENAI_API_KEY"))
        self.context.add_message({"role": "user", "content": "Say two short sentences."})

    # EXACT CODE FROM DOCS:
    async def generate_response(self):
        response = await self.llm.chat(messages=self.context.messages, stream=True)
        buffer = ""
        
        async for chunk in response:
            if chunk.content:
                buffer += chunk.content
                
                # Yield on sentence boundaries
                while any(end in buffer for end in [". ", "! ", "? "]):
                    for end in [". ", "! ", "? "]:
                        if end in buffer:
                            sentence, buffer = buffer.split(end, 1)
                            yield sentence + end.strip() + " "
                            break
        
        # Yield remaining content
        if buffer.strip():
            yield buffer

async def test_sentence_buffering():
    agent = SentenceBufferAgent()
    sentences = []
    async for chunk in agent.generate_response():
        sentences.append(chunk)
        print(f"   Sentence: '{chunk}'")
    return sentences

result = asyncio.run(test_sentence_buffering())
print(f"   ✅ Sentence buffering works ({len(result)} chunks)")

# =============================================================================
# SNIPPET 4: Time to First Chunk (lines 192-212)
# =============================================================================
print("\n4. Time to First Chunk (lines 192-212)")
print("-" * 40)

class TTFCAgent(OutputAgentNode):
    def __init__(self):
        super().__init__(name="ttfc-agent")
        self.llm = OpenAIClient(model="gpt-4o-mini", api_key=os.getenv("OPENAI_API_KEY"))
        self.context.add_message({"role": "user", "content": "Hello"})

    # EXACT CODE FROM DOCS:
    async def generate_response(self):
        start = time.time()
        first_chunk_sent = False
        
        response = await self.llm.chat(
            messages=self.context.messages,
            stream=True
        )
        
        async for chunk in response:
            if chunk.content:
                if not first_chunk_sent:
                    ttfc = (time.time() - start) * 1000
                    print(f"   Time to first chunk: {ttfc:.0f}ms")
                    first_chunk_sent = True
                
                yield chunk.content

async def test_ttfc():
    agent = TTFCAgent()
    output = ""
    async for chunk in agent.generate_response():
        output += chunk
    return output

result = asyncio.run(test_ttfc())
print(f"   ✅ TTFC measurement works")

print("\n" + "=" * 60)
print("ALL streaming.mdx SNIPPETS VERIFIED ✅")
print("=" * 60)
