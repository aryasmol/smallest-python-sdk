# LLM Config Tests

Interactive notebooks to test code examples from the LLM documentation.

## Notebooks

| File | Docs | Description |
|------|------|-------------|
| `01_prompts.ipynb` | prompts.mdx | System prompt structures |
| `02_llm_settings.ipynb` | llm-settings.mdx | Model selection, temperature, streaming |
| `03_byom.ipynb` | byom.mdx | Custom providers (Groq, Together, Ollama, vLLM) |

## Requirements

```bash
pip install openai
```

## API Keys Needed

| Provider | Env Variable | Get Key |
|----------|--------------|---------|
| OpenAI | `OPENAI_API_KEY` | [platform.openai.com](https://platform.openai.com) |
| Groq | `GROQ_API_KEY` | [console.groq.com](https://console.groq.com) |
| Together | `TOGETHER_API_KEY` | [together.ai](https://together.ai) |
