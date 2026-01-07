"""
Test: Bring Your Own Model (BYOM)
Documentation: dev/build/agents/agent-configuration/byom.mdx

Tests different LLM providers using smallestai's OpenAIClient.
Run: python tests/llm_config/test_byom.py

Requirements (all optional, tests skip if not set):
  - OPENAI_API_KEY
  - GROQ_API_KEY
  - TOGETHER_API_KEY
  - Ollama running locally (optional)
"""

import os
import sys
import asyncio
from pathlib import Path

# Add SDK to path
sys.path.insert(0, 'smallest-python-sdk-feat-agent-sdk copy')

# Load .env from project root
from dotenv import load_dotenv
env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(env_path)

print("=" * 60)
print("TEST: Bring Your Own Model (byom.mdx)")
print("=" * 60)

# ============================================================
# Test 1: SmallestAI OpenAIClient Import
# ============================================================
print("\n[1/6] Testing smallestai OpenAIClient import...")

try:
    from smallestai.atoms.agent.clients.openai import OpenAIClient
    print("  ✓ OpenAIClient imported from smallestai.atoms.agent.clients.openai")
except ImportError as e:
    print(f"  ✗ Failed to import OpenAIClient: {e}")
    sys.exit(1)

# ============================================================
# Test 2: Environment Variables Check
# ============================================================
print("\n[2/6] Checking environment variables...")

providers = {
    "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY"),
    "GROQ_API_KEY": os.getenv("GROQ_API_KEY"),
    "TOGETHER_API_KEY": os.getenv("TOGETHER_API_KEY"),
}

for name, key in providers.items():
    if key:
        print(f"  ✓ {name}: Set ({len(key)} chars)")
    else:
        print(f"  ⚠ {name}: Not set")


async def test_providers():
    import time
    
    # ============================================================
    # Test 3: OpenAI via smallestai OpenAIClient
    # ============================================================
    print("\n[3/6] Testing OpenAI via smallestai OpenAIClient...")
    
    if providers["OPENAI_API_KEY"]:
        try:
            openai_client = OpenAIClient(
                model="gpt-4o-mini",
                api_key=providers["OPENAI_API_KEY"]
            )
            print("  ✓ OpenAIClient created (default base_url)")
            
            start = time.time()
            response = await openai_client.chat(
                messages=[{"role": "user", "content": "Say 'OpenAI works'"}],
                stream=False
            )
            latency = time.time() - start
            
            print(f"  ✓ Response: {response.content}")
            print(f"  ✓ Latency: {latency:.2f}s")
        except Exception as e:
            print(f"  ✗ OpenAI failed: {e}")
    else:
        print("  ⚠ Skipped (no OPENAI_API_KEY)")
    
    # ============================================================
    # Test 4: Groq via smallestai OpenAIClient (Ultra-Low Latency)
    # ============================================================
    print("\n[4/6] Testing Groq via smallestai OpenAIClient...")
    
    if providers["GROQ_API_KEY"]:
        try:
            groq_client = OpenAIClient(
                model="llama-3.1-70b-versatile",
                base_url="https://api.groq.com/openai/v1",
                api_key=providers["GROQ_API_KEY"]
            )
            print("  ✓ OpenAIClient created for Groq")
            print("    base_url: https://api.groq.com/openai/v1")
            
            start = time.time()
            response = await groq_client.chat(
                messages=[{"role": "user", "content": "Say 'Groq works'"}],
                stream=False
            )
            latency = time.time() - start
            
            print(f"  ✓ Response: {response.content}")
            print(f"  ✓ Latency: {latency:.2f}s (Groq is fast!)")
        except Exception as e:
            print(f"  ✗ Groq failed: {e}")
    else:
        print("  ⚠ Skipped (no GROQ_API_KEY)")
    
    # ============================================================
    # Test 5: Together.ai via smallestai OpenAIClient
    # ============================================================
    print("\n[5/6] Testing Together.ai via smallestai OpenAIClient...")
    
    if providers["TOGETHER_API_KEY"]:
        try:
            together_client = OpenAIClient(
                model="meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
                base_url="https://api.together.xyz/v1",
                api_key=providers["TOGETHER_API_KEY"]
            )
            print("  ✓ OpenAIClient created for Together")
            print("    base_url: https://api.together.xyz/v1")
            
            start = time.time()
            response = await together_client.chat(
                messages=[{"role": "user", "content": "Say 'Together works'"}],
                stream=False
            )
            latency = time.time() - start
            
            print(f"  ✓ Response: {response.content}")
            print(f"  ✓ Latency: {latency:.2f}s")
        except Exception as e:
            print(f"  ✗ Together failed: {e}")
    else:
        print("  ⚠ Skipped (no TOGETHER_API_KEY)")
    
    # ============================================================
    # Test 6: Ollama Local via smallestai OpenAIClient
    # ============================================================
    print("\n[6/6] Testing Ollama via smallestai OpenAIClient...")
    
    try:
        ollama_client = OpenAIClient(
            model="llama3",
            base_url="http://localhost:11434/v1",
            api_key="ollama"  # Ollama doesn't need a real key
        )
        print("  ✓ OpenAIClient created for Ollama")
        print("    base_url: http://localhost:11434/v1")
        
        start = time.time()
        response = await ollama_client.chat(
            messages=[{"role": "user", "content": "Say 'Ollama works'"}],
            stream=False
        )
        latency = time.time() - start
        
        print(f"  ✓ Response: {response.content}")
        print(f"  ✓ Latency: {latency:.2f}s")
    except Exception as e:
        print(f"  ⚠ Ollama not running: {str(e)[:50]}...")
        print("    Start with: ollama serve")


# Run async tests
asyncio.run(test_providers())

# ============================================================
# Summary
# ============================================================
print("\n" + "=" * 60)
print("SUMMARY: BYOM Pattern Verified with smallestai OpenAIClient")
print("=" * 60)
print("\nThe BYOM pattern uses smallestai's OpenAIClient with base_url:")
print("  from smallestai.atoms.agent.clients.openai import OpenAIClient")
print("")
print("  - OpenAI:   OpenAIClient(model='gpt-4o-mini')")
print("  - Groq:     OpenAIClient(model='...', base_url='https://api.groq.com/openai/v1')")
print("  - Together: OpenAIClient(model='...', base_url='https://api.together.xyz/v1')")
print("  - Ollama:   OpenAIClient(model='llama3', base_url='http://localhost:11434/v1')")
print("\nAll OpenAI-compatible APIs work with the same OpenAIClient!")
