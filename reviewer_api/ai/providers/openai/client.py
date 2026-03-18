import openai
from openai import AsyncOpenAI
from tenacity import (
    AsyncRetrying,
    retry_if_exception_type,
    retry_if_not_exception_type,
    stop_after_attempt,
    wait_random,
)

from reviewer_api.ai.base import BaseLLM
from reviewer_api.settings import settings


class OpenAILLM(BaseLLM):
    def __init__(self):
        cfg = settings.PROVIDER_CONFIG
        self._client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self._models: list[str] = [cfg.model] + cfg.fallback_models
        self._retry_kwargs = dict(
            retry=retry_if_exception_type(openai.APIError) & retry_if_not_exception_type(openai.RateLimitError),
            stop=stop_after_attempt(cfg.max_retries),
            wait=wait_random(cfg.retry_wait_min, cfg.retry_wait_max),
            reraise=True,
        )

    async def chat(self, messages: list[dict]) -> str:
        models = self._models
        last_err: Exception | None = None
        for m in models:
            try:
                async for attempt in AsyncRetrying(**self._retry_kwargs):
                    with attempt:
                        response = await self._client.chat.completions.create(
                            model=m,
                            messages=messages,
                        )
                return response.choices[0].message.content
            except (openai.RateLimitError, openai.APIStatusError) as e:
                last_err = e
                continue
        raise last_err
