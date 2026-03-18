from reviewer_api.run_mode import GitProvider
from .base import BaseGit


def create_git_client() -> BaseGit:
    from reviewer_api.settings import settings
    provider = settings.run_mode.git_provider
    if provider == GitProvider.GITLAB:
        from .providers.gitlab.client import GitLabClient
        return GitLabClient()
    if provider == GitProvider.GITHUB:
        from .providers.github.client import GitHubClient
        return GitHubClient()
    raise RuntimeError(f"Unknown git provider {provider!r}.")
