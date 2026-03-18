from reviewer_api.run_mode import AIProvider
from .base import BaseLLM


def create_llm() -> BaseLLM:
    from reviewer_api.settings import settings
    provider = settings.run_mode.ai_provider
    if provider == AIProvider.OPENAI:
        from .providers.openai.client import OpenAILLM
        return OpenAILLM()
    if provider == AIProvider.CODEX:
        from .providers.codex.client import CodexLLM
        return CodexLLM()
    if provider == AIProvider.CLAUDE:
        from .providers.claude.client import ClaudeLLM
        return ClaudeLLM()
    raise RuntimeError(f"Unknown AI_PROVIDER {provider!r}.")
