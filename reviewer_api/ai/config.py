import importlib
import tomllib
from pathlib import Path

from pydantic import BaseModel


class ProviderConfig(BaseModel):
    required_env_vars: list[str] = []


def load_provider_config(provider) -> ProviderConfig:
    config_path = Path(__file__).parent / "providers" / provider.value / "config.toml"
    if not config_path.exists():
        raise RuntimeError(f"Unknown AI_PROVIDER {provider.value!r}: config not found at {config_path}")
    module = importlib.import_module(f"reviewer_api.ai.providers.{provider.value}")
    raw = tomllib.loads(config_path.read_text())["provider"]
    return module.Config(**raw)
