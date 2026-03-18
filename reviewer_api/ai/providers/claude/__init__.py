from reviewer_api.ai.config import ProviderConfig


class Config(ProviderConfig):
    model: str
    fallback_models: list[str] = []
    max_retries: int
    retry_wait_min: int
    retry_wait_max: int
    max_prompt_tokens: int
    max_output_tokens: int
