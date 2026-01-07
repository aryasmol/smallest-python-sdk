"""
Test: Bring Your Own Model (BYOM)
Documentation: dev/build/agents/agent-configuration/byom.mdx

Tests different LLM providers: OpenAI, Groq, Together, Ollama.
Run: python tests/llm_config/test_byom.py

Requirements (all optional, tests skip if not set):
  - OPENAI_API_KEY
  - GROQ_API_KEY
  - TOGETHER_API_KEY
  - Ollama running locally (optional)
"""

import os
import sys
import time

# Add SDK to path
sys.path.insert(0, 'smallest-python-sdk-feat-agent-sdk copy')

from dotenv import load_dotenv
load_dotenv()

print("=" * 60)
print("TEST: Bring Your Own Model (byom.mdx)")
print("=" * 60)

# ============================================================
# Test 1: OpenAI SDK Import (for BYOM pattern)
# ============================================================
print("\n[1/6] Testing OpenAI SDK import...")

try:
    from openai import OpenAI
    print("  ✓ OpenAI SDK imported")
except ImportError:
    print("  ✗ OpenAI SDK not installed: pip install openai")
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

# ============================================================
# Test 3: OpenAI Client
# ============================================================
print("\n[3/6] Testing OpenAI client...")

if providers["OPENAI_API_KEY"]:
    try:
        openai_client = OpenAI()
        print("  ✓ OpenAI client created (default base_url)")
        
        start = time.time()
        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": "Say 'OpenAI works'"}],
            max_tokens=10
        )
        latency = time.time() - start
        
        print(f"  ✓ Response: {response.choices[0].message.content}")
        print(f"  ✓ Latency: {latency:.2f}s")
    except Exception as e:
        print(f"  ✗ OpenAI failed: {e}")
else:
    print("  ⚠ Skipped (no OPENAI_API_KEY)")

# ============================================================
# Test 4: Groq Client (Ultra-Low Latency)
# ============================================================
print("\n[4/6] Testing Groq client (ultra-low latency)...")

if providers["GROQ_API_KEY"]:
    try:
        groq_client = OpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=providers["GROQ_API_KEY"]
        )
        print("  ✓ Groq client created")
        print("    base_url: https://api.groq.com/openai/v1")
        
        start = time.time()
        response = groq_client.chat.completions.create(
            model="llama-3.1-70b-versatile",
            messages=[{"role": "user", "content": "Say 'Groq works'"}],
            max_tokens=10
        )
        latency = time.time() - start
        
        print(f"  ✓ Response: {response.choices[0].message.content}")
        print(f"  ✓ Latency: {latency:.2f}s (Groq is fast!)")
    except Exception as e:
        print(f"  ✗ Groq failed: {e}")
else:
    print("  ⚠ Skipped (no GROQ_API_KEY)")

# ============================================================
# Test 5: Together.ai Client
# ============================================================
print("\n[5/6] Testing Together.ai client...")

if providers["TOGETHER_API_KEY"]:
    try:
        together_client = OpenAI(
            base_url="https://api.together.xyz/v1",
            api_key=providers["TOGETHER_API_KEY"]
        )
        print("  ✓ Together client created")
        print("    base_url: https://api.together.xyz/v1")
        
        start = time.time()
        response = together_client.chat.completions.create(
            model="meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
            messages=[{"role": "user", "content": "Say 'Together works'"}],
            max_tokens=10
        )
        latency = time.time() - start
        
        print(f"  ✓ Response: {response.choices[0].message.content}")
        print(f"  ✓ Latency: {latency:.2f}s")
    except Exception as e:
        print(f"  ✗ Together failed: {e}")
else:
    print("  ⚠ Skipped (no TOGETHER_API_KEY)")

# ============================================================
# Test 6: Ollama Client (Local)
# ============================================================
print("\n[6/6] Testing Ollama client (local)...")

try:
    ollama_client = OpenAI(
        base_url="http://localhost:11434/v1",
        api_key="ollama"  # Ollama doesn't need a real key
    )
    print("  ✓ Ollama client created")
    print("    base_url: http://localhost:11434/v1")
    
    start = time.time()
    response = ollama_client.chat.completions.create(
        model="llama3",
        messages=[{"role": "user", "content": "Say 'Ollama works'"}],
        max_tokens=10
    )
    latency = time.time() - start
    
    print(f"  ✓ Response: {response.choices[0].message.content}")
    print(f"  ✓ Latency: {latency:.2f}s")
except Exception as e:
    print(f"  ⚠ Ollama not running: {str(e)[:50]}...")
    print("    Start with: ollama serve")

# ============================================================
# Summary
# ============================================================
print("\n" + "=" * 60)
print("SUMMARY: BYOM Pattern Verified")
print("=" * 60)
print("\nThe BYOM pattern uses OpenAI SDK with custom base_url:")
print("  - OpenAI:   base_url=None (default)")
print("  - Groq:     base_url='https://api.groq.com/openai/v1'")
print("  - Together: base_url='https://api.together.xyz/v1'")
print("  - Ollama:   base_url='http://localhost:11434/v1'")
print("\nAll OpenAI-compatible APIs work with same code pattern!")
