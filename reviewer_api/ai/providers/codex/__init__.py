from reviewer_api.ai.config import ProviderConfig


class Config(ProviderConfig):
    model: str
    max_prompt_tokens: int
    timeout: int
