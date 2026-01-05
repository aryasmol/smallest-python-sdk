"""
Test file for LLM Configuration code examples from the docs.
This validates the code snippets in:
- prompts.mdx (system prompts)
- llm-settings.mdx (LLM client setup)
- byom.mdx (custom providers)
"""
import os
import asyncio

# Mock imports for testing (these would be real in production)
# from smallestai.atoms.agent.clients.openai import OpenAIClient
# from smallestai.atoms.agent.nodes import OutputAgentNode

# ============================================================
# MOCK CLASSES (for testing without the actual SDK)
# ============================================================

class MockOpenAIClient:
    """Mock OpenAI client for testing."""
    def __init__(self, model, base_url=None, api_key=None, temperature=0.7, max_tokens=1024):
        self.model = model
        self.base_url = base_url
        self.api_key = api_key
        self.temperature = temperature
        self.max_tokens = max_tokens
        print(f"✓ OpenAIClient initialized: model={model}, base_url={base_url}")
    
    async def chat(self, messages, stream=True, tools=None):
        """Mock chat method that yields chunks."""
        response = "Hello! I'm a mock response."
        for word in response.split():
            yield type('Chunk', (), {'content': word + " "})()


class MockOutputAgentNode:
    """Mock base class for testing agent patterns."""
    def __init__(self, name):
        self.name = name
        self.context = MockContext()
        self.llm = None
        print(f"✓ Agent '{name}' initialized")


class MockContext:
    """Mock context for message storage."""
    def __init__(self):
        self.messages = []
    
    def add_message(self, msg):
        self.messages.append(msg)
        print(f"✓ Added message: role={msg.get('role')}")


# ============================================================
# TEST: System Prompts (from prompts.mdx)
# ============================================================

def test_system_prompts():
    print("\n--- Testing System Prompts ---")
    
    context = MockContext()
    
    # Basic structure example
    context.add_message({
        "role": "system",
        "content": """You are a customer support agent for Acme Corp.

Your role:
- Help customers with orders, returns, and product questions
- Be friendly but concise
- Use tools to look up order information

Rules:
- Never discuss competitors
- Escalate billing disputes to a human
- Keep responses under 2 sentences when possible"""
    })
    
    assert len(context.messages) == 1
    assert context.messages[0]["role"] == "system"
    print("✓ System prompt test passed")


# ============================================================
# TEST: LLM Settings (from llm-settings.mdx)
# ============================================================

def test_llm_basic_config():
    print("\n--- Testing LLM Basic Config ---")
    
    # Basic configuration
    llm = MockOpenAIClient(
        model="gpt-4o-mini",
        temperature=0.5,
        max_tokens=200
    )
    
    assert llm.model == "gpt-4o-mini"
    assert llm.temperature == 0.5
    assert llm.max_tokens == 200
    print("✓ Basic LLM config test passed")


def test_llm_providers():
    print("\n--- Testing LLM Providers ---")
    
    # OpenAI (Default)
    openai_llm = MockOpenAIClient(
        model="gpt-4o-mini",
        api_key=os.getenv("OPENAI_API_KEY", "test-key")
    )
    assert openai_llm.base_url is None
    
    # Groq
    groq_llm = MockOpenAIClient(
        model="llama-3.1-70b-versatile",
        base_url="https://api.groq.com/openai/v1",
        api_key=os.getenv("GROQ_API_KEY", "test-key")
    )
    assert "groq.com" in groq_llm.base_url
    
    # Azure OpenAI
    azure_llm = MockOpenAIClient(
        model="gpt-4",
        base_url="https://YOUR-RESOURCE.openai.azure.com/openai/deployments/YOUR-DEPLOYMENT",
        api_key=os.getenv("AZURE_OPENAI_API_KEY", "test-key")
    )
    assert "azure.com" in azure_llm.base_url
    
    # Together.ai
    together_llm = MockOpenAIClient(
        model="meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
        base_url="https://api.together.xyz/v1",
        api_key=os.getenv("TOGETHER_API_KEY", "test-key")
    )
    assert "together.xyz" in together_llm.base_url
    
    print("✓ All provider config tests passed")


# ============================================================
# TEST: BYOM (from byom.mdx)
# ============================================================

def test_byom_ollama():
    print("\n--- Testing BYOM: Ollama ---")
    
    llm = MockOpenAIClient(
        model="llama3",
        base_url="http://localhost:11434/v1"
    )
    
    assert llm.model == "llama3"
    assert "localhost" in llm.base_url
    print("✓ Ollama config test passed")


def test_byom_vllm():
    print("\n--- Testing BYOM: vLLM ---")
    
    llm = MockOpenAIClient(
        model="meta-llama/Llama-3-8B-Instruct",
        base_url="http://localhost:8000/v1"
    )
    
    assert "localhost:8000" in llm.base_url
    print("✓ vLLM config test passed")


async def test_streaming():
    print("\n--- Testing Streaming ---")
    
    llm = MockOpenAIClient(model="gpt-4o-mini")
    messages = [{"role": "user", "content": "Hello"}]
    
    response_text = ""
    async for chunk in llm.chat(messages=messages, stream=True):
        if chunk.content:
            response_text += chunk.content
    
    assert len(response_text) > 0
    print(f"✓ Streaming test passed: '{response_text.strip()}'")


# ============================================================
# RUN ALL TESTS
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("LLM Configuration Tests")
    print("=" * 60)
    
    # Sync tests
    test_system_prompts()
    test_llm_basic_config()
    test_llm_providers()
    test_byom_ollama()
    test_byom_vllm()
    
    # Async tests
    asyncio.run(test_streaming())
    
    print("\n" + "=" * 60)
    print("All tests passed! ✓")
    print("=" * 60)
