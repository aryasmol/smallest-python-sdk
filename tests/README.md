# SDK Test Files

Runnable test files organized to mirror the documentation structure.

## Structure

```
tests/
├── agent-patterns/          # dev/build/agents/agent-patterns/
│   ├── streaming_basic.py   # streaming.mdx
│   ├── streaming_tools.py   # streaming.mdx (with tools)
│   ├── interruption_handling.py  # interruption-handling.mdx
│   ├── state_management.py  # state-management.mdx
│   └── multi_agent.py       # multi-agent-orchestration.mdx
│
├── tools-functions/         # dev/build/agents/tools-functions/
│   ├── tool_calling.py      # overview.mdx
│   └── builtin_actions.py   # built-in-tools.mdx
│
└── llm_config/              # LLM configuration tests
    └── ...
```

## Running Tests

### Local Testing

1. Start the agent server:
   ```bash
   python tests/agent-patterns/streaming_basic.py
   ```

2. In another terminal, connect:
   ```bash
   smallestai agent chat
   ```

### Syntax Check

```bash
python -c "import tests.agent_patterns.streaming_basic"
```

## Requirements

- `smallestai` SDK installed
- `OPENAI_API_KEY` environment variable set
- Python 3.10+
