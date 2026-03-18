from functools import cached_property
from pathlib import Path

from dotenv import load_dotenv
from pydantic import computed_field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV_FILE = Path(__file__).parent.parent / ".env"
load_dotenv(_ENV_FILE)

from reviewer_api.ai.config import ProviderConfig, load_provider_config
from reviewer_api.run_mode import RunMode
from reviewer_api.utils import validate_required_vars


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        case_sensitive=False,
        arbitrary_types_allowed=True,
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )

    run_mode: RunMode

    # Auth
    API_KEY: str

    # Git tokens
    GITLAB_TOKEN: str | None = None
    GITHUB_TOKEN: str | None = None

    # AI credentials
    OPENAI_API_KEY: str | None = None
    ANTHROPIC_API_KEY: str | None = None


    @model_validator(mode="after")
    def validate_providers(self) -> "Settings":
        validate_required_vars(self.run_mode.git_provider.value, self.run_mode.git_provider.required_env_vars)
        validate_required_vars(self.run_mode.ai_provider.value, self.run_mode.ai_provider.required_env_vars)
        return self

    @computed_field
    @cached_property
    def PROVIDER_CONFIG(self) -> ProviderConfig:
        return load_provider_config(self.run_mode.ai_provider)


class LazySettings:
    _wrapped: Settings | None = None

    def configure(self, run_mode: RunMode) -> None:
        self._wrapped = Settings(run_mode=run_mode)

    def __getattr__(self, name: str):
        if self._wrapped is None:
            raise RuntimeError("Settings not configured. Call settings.configure(run_mode) first.")
        return getattr(self._wrapped, name)


settings = LazySettings()
