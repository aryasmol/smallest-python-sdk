# SDK Test Files

Runnable test files that verify documentation code examples. Each file has debug output showing exactly which components work.

## Quick Start

```bash
# Set your API key
export OPENAI_API_KEY="your-key"

# Run any test
python tests/llm_config/test_prompts.py
python tests/agent-patterns/streaming_basic.py
```

## Test Structure

Tests are organized to mirror the documentation:

```
tests/
├── README.md
│
├── llm_config/                    # dev/build/agents/agent-configuration/
│   ├── test_prompts.py            # prompts.mdx
│   ├── test_llm_settings.py       # llm-settings.mdx
│   └── test_byom.py               # byom.mdx
│
├── agent-patterns/                # dev/build/agents/agent-patterns/
│   ├── streaming_basic.py         # streaming.mdx
│   ├── streaming_tools.py         # streaming.mdx (with tools)
│   ├── interruption_handling.py   # interruption-handling.mdx
│   ├── state_management.py        # state-management.mdx
│   └── multi_agent.py             # multi-agent-orchestration.mdx
│
└── tools-functions/               # dev/build/agents/tools-functions/
    ├── tool_calling.py            # overview.mdx
    └── builtin_actions.py         # built-in-tools.mdx
```

---

## Running Tests

### LLM Config Tests (No Server Needed)

These run instantly and verify SDK components:

```bash
# Test system prompts structure
python tests/llm_config/test_prompts.py

# Test LLM client, streaming, tools (needs OPENAI_API_KEY)
python tests/llm_config/test_llm_settings.py

# Test BYOM providers: Groq, Together, Ollama
python tests/llm_config/test_byom.py
```

**Expected Output:**
```
============================================================
TEST: System Prompts (prompts.mdx)
============================================================

[1/4] Testing basic prompt structure...
  ✓ System prompt added
  ✓ Messages count: 1
  ...

SUMMARY: All prompt tests passed!
```

### Agent Pattern Tests (Server + Chat Required)

These start a WebSocket server:

**Terminal 1 - Start the agent:**
```bash
python tests/agent-patterns/streaming_basic.py
```

**Terminal 2 - Connect and chat:**
```bash
smallestai agent chat
```

**Test each pattern:**
| File | What to test |
|------|--------------|
| `streaming_basic.py` | Type any message, see streaming response |
| `streaming_tools.py` | Ask "What's the weather in NYC?" |
| `interruption_handling.py` | Start typing while agent responds |
| `state_management.py` | Chat multiple turns, see turn count |
| `multi_agent.py` | Ask sales or support questions |

---

## Environment Variables

| Variable | Required For | Get From |
|----------|--------------|----------|
| `OPENAI_API_KEY` | Most tests | [OpenAI Platform](https://platform.openai.com/api-keys) |
| `GROQ_API_KEY` | Groq tests | [Groq Console](https://console.groq.com) |
| `TOGETHER_API_KEY` | Together tests | [Together.ai](https://together.ai) |

Set in `.env` file or export:
```bash
export OPENAI_API_KEY="sk-..."
export GROQ_API_KEY="gsk_..."
```

---

## Debug Output Guide

All tests print status for each component:

- ✓ = Component works
- ✗ = Component failed (see error)
- ⚠ = Skipped (usually missing API key)

Example output from `test_llm_settings.py`:
```
[1/5] Testing SDK imports...
  ✓ OpenAIClient imported
  ✓ ToolRegistry imported
  ✓ function_tool imported

[2/5] Testing basic LLM configuration...
  ✓ OPENAI_API_KEY found (51 chars)
  ✓ OpenAIClient created
    Model: gpt-4o-mini
    Temperature: 0.5

[3/5] Testing tool registration...
  ✓ Tool 'get_weather' defined
  ✓ ToolRegistry created
  ✓ Tool registered: ['get_weather']
  ✓ Schema generated: 1 tool(s)

[4/5] Testing streaming chat...
  ✓ Stream started
  ✓ Stream completed
    Chunks received: 3
    Response: test passed...

[5/5] Testing tool calling...
  ✓ LLM called tools: ['get_weather']
  ✓ Tools executed: 1 result(s)

SUMMARY
  SDK Imports:     ✓
  LLM Config:      ✓
  Tool Registry:   ✓
  Streaming:       ✓
  Tool Calling:    ✓
```

---

## Requirements

- Python 3.10+
- `smallestai` SDK installed
- API keys in environment
