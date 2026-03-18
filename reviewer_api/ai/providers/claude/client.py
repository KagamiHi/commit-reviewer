import anthropic
from tenacity import (
    AsyncRetrying,
    retry_if_exception_type,
    retry_if_not_exception_type,
    stop_after_attempt,
    wait_random,
)

from reviewer_api.ai.base import BaseLLM
from reviewer_api.settings import settings


class ClaudeLLM(BaseLLM):
    def __init__(self):
        cfg = settings.PROVIDER_CONFIG
        self._client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
        self._models: list[str] = [cfg.model] + cfg.fallback_models
        self._max_output_tokens: int = cfg.max_output_tokens
        self._retry_kwargs = dict(
            retry=retry_if_exception_type(anthropic.APIError) & retry_if_not_exception_type(anthropic.RateLimitError),
            stop=stop_after_attempt(cfg.max_retries),
            wait=wait_random(cfg.retry_wait_min, cfg.retry_wait_max),
            reraise=True,
        )

    async def chat(self, messages: list[dict]) -> str:
        system = next((m["content"] for m in messages if m["role"] == "system"), None)
        user_messages = [m for m in messages if m["role"] != "system"]
        models = self._models
        last_err: Exception | None = None
        for m in models:
            try:
                async for attempt in AsyncRetrying(**self._retry_kwargs):
                    with attempt:
                        kwargs = dict(model=m, max_tokens=self._max_output_tokens, messages=user_messages)
                        if system:
                            kwargs["system"] = system
                        response = await self._client.messages.create(**kwargs)
                return response.content[0].text
            except (anthropic.RateLimitError, anthropic.APIStatusError) as e:
                last_err = e
                continue
        raise last_err
