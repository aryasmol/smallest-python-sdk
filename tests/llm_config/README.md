# LLM Configuration Tests

This folder contains tests that validate the code examples in the LLM documentation.

## Files

| File | Tests |
|------|-------|
| `test_llm_config.py` | System prompts, LLM settings, BYOM providers |

## Running Tests

```bash
cd tests/llm_config
python test_llm_config.py
```

## What's Tested

1. **System Prompts** - Message structure from `prompts.mdx`
2. **LLM Basic Config** - OpenAIClient parameters from `llm-settings.mdx`
3. **Provider Configs** - Groq, Azure, Together from `byom.mdx`
4. **Local Models** - Ollama, vLLM endpoints
5. **Streaming** - Async chunk iteration pattern
