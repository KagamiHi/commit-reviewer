import os


def validate_required_vars(provider: str, vars: list[str]) -> None:
    missing = [v for v in vars if not os.getenv(v)]
    if missing:
        raise RuntimeError(
            f"Provider {provider!r} requires environment variables that are not set: {', '.join(missing)}"
        )
