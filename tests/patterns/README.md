# Pattern Tests

This directory contains runnable test files that verify the code examples from the documentation.

## Test Files

| File | Documentation Page | What it Tests |
|------|-------------------|---------------|
| `streaming_basic.py` | agent-patterns/streaming | Basic streaming with `generate_response()` |
| `streaming_tools.py` | agent-patterns/streaming | Streaming with tool calls |
| `interruption_handling.py` | agent-patterns/interruption-handling | Interrupt handling with `is_interruptible` |
| `state_management.py` | agent-patterns/state-management | Session state, context, turn counting |
| `tool_calling.py` | tools-functions/* | Tool registry, execution, built-in actions |
| `multi_agent.py` | agent-patterns/multi-agent-orchestration | Router pattern with multiple agents |

## Running Tests

### Option 1: Local Testing with CLI

1. Start the agent server:
   ```bash
   python tests/patterns/streaming_basic.py
   ```

2. In another terminal, connect:
   ```bash
   smallestai agent chat
   ```

### Option 2: Import and Verify Syntax

```bash
python -c "from tests.patterns.streaming_basic import *"
```

## Requirements

- `smallestai` SDK installed
- `OPENAI_API_KEY` environment variable set
- Python 3.10+
