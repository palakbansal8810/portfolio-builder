from openai import AsyncOpenAI

from ..config import config

# The OpenAI SDK talks to any OpenAI-compatible API through base_url.
# `llm` (Groq by default) runs the builder agent and chat edits.
llm = AsyncOpenAI(api_key=config.llm_key or "unset", base_url=config.llm_base_url)

# `gemini` (free tier) parses resumes into JSON.
gemini = AsyncOpenAI(api_key=config.gemini_key or "unset", base_url=config.gemini_base_url)
