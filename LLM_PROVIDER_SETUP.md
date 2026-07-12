# LLM Provider Setup Guide

This guide explains how to switch between OpenAI and Groq in the trading agents system.

## Overview

The system now supports multiple LLM providers:
- **OpenAI** (GPT-4, GPT-3.5, etc.)
- **Groq** (Mixtral, Llama 2, etc.)

## Configuration

Set the following environment variables in your `.env` file:

### Using OpenAI (Default)

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-openai-api-key
OPENAI_MODEL=gpt-4
LLM_TEMPERATURE=0.2
```

**Available OpenAI Models:**
- `gpt-4` - Most capable, recommended
- `gpt-3.5-turbo` - Faster and cheaper
- `gpt-4-turbo` - Updated GPT-4 with improvements

### Using Groq

```env
LLM_PROVIDER=groq
GROQ_API_KEY=your-groq-api-key
GROQ_MODEL=mixtral-8x7b-32768
LLM_TEMPERATURE=0.2
```

**Available Groq Models:**
- `mixtral-8x7b-32768` - Default, high quality
- `llama2-70b-4096` - Llama 2 large model
- `llama-2-13b` - Llama 2 smaller model

## Key Changes

### 1. New LLM Factory (`src/core/llm.py`)
Central utility that initializes the appropriate LLM instance based on configuration:

```python
from src.core.llm import get_llm

llm = get_llm()  # Returns ChatOpenAI or ChatGroq based on settings
```

### 2. Updated Configuration (`src/core/config.py`)
New settings:
- `llm_provider` - Which provider to use ("openai" or "groq")
- `openai_api_key` - OpenAI API key (optional if using Groq)
- `openai_model` - OpenAI model name
- `groq_api_key` - Groq API key (optional if using OpenAI)
- `groq_model` - Groq model name
- `llm_temperature` - Temperature for both providers

### 3. Updated All Agents
All agents now use the factory function:
- `FundamentalAgent`
- `TechnicalAgent`
- `NewsAgent`
- `QuantAgent`

Each agent previously had:
```python
self.llm = ChatOpenAI(...)
```

Now they all use:
```python
self.llm = get_llm()
```

## Installation

The new `langchain-groq` dependency is already added to `pyproject.toml`:

```bash
pip install langchain-groq
```

Or reinstall the entire project:
```bash
pip install -e .
```

## Usage Example

### Switch to Groq in Your .env:
```env
LLM_PROVIDER=groq
GROQ_API_KEY=gsk_your_groq_key
GROQ_MODEL=mixtral-8x7b-32768
```

### Run Your Application
```bash
python main.py
# or
uvicorn src.api.main:app --reload
```

The agents will automatically use Groq for all LLM calls!

## Error Handling

If you get an error like:
```
ValueError: openai_api_key is required when llm_provider is 'openai'
```

Make sure your required API key is set in `.env`. The system validates that the appropriate API key is available when you select a provider.

## Cost Considerations

- **OpenAI GPT-4**: ~$0.03 per 1K tokens (input), ~$0.06 per 1K tokens (output)
- **OpenAI GPT-3.5**: ~$0.0005 per 1K tokens (input), ~$0.0015 per 1K tokens (output)
- **Groq Mixtral**: Generally cheaper and faster (pay per token model)

## Temperature Settings

Adjust `LLM_TEMPERATURE` to control response variability:
- **Lower (0.0-0.3)**: More deterministic, good for trading signals
- **Higher (0.7-1.0)**: More creative/varied responses

The default is `0.2` for consistent analysis.

## Troubleshooting

### "Unsupported LLM provider" Error
Check that `LLM_PROVIDER` is set to either `"openai"` or `"groq"` (case-insensitive).

### API Key Not Found
Ensure the correct API key environment variable is set:
- For OpenAI: `OPENAI_API_KEY`
- For Groq: `GROQ_API_KEY`

### Slow Responses
Try switching to Groq for faster inference. Groq specializes in fast LLM inference.

## Future Providers

To add more providers (e.g., Anthropic Claude, Azure OpenAI), extend `src/core/llm.py`:

```python
elif provider == "anthropic":
    from langchain_anthropic import ChatAnthropic
    return ChatAnthropic(model=settings.anthropic_model, ...)
```

Then update `src/core/config.py` to add the new settings.
