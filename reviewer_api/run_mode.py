import argparse
from dataclasses import dataclass
from enum import Enum


class GitProvider(str, Enum):
    GITLAB = "gitlab"
    GITHUB = "github"

    @property
    def required_env_vars(self) -> list[str]:
        return {
            GitProvider.GITLAB: ["GITLAB_TOKEN"],
            GitProvider.GITHUB: ["GITHUB_TOKEN"],
        }[self]


class AIProvider(str, Enum):
    OPENAI = "openai"
    CODEX = "codex"
    CLAUDE = "claude"

    @property
    def required_env_vars(self) -> list[str]:
        return {
            AIProvider.OPENAI: ["OPENAI_API_KEY"],
            AIProvider.CODEX: ["OPENAI_API_KEY"],
            AIProvider.CLAUDE: ["ANTHROPIC_API_KEY"],
        }[self]


@dataclass
class RunMode:
    git_provider: GitProvider
    ai_provider: AIProvider

    @classmethod
    def from_args(cls) -> "RunMode":
        parser = argparse.ArgumentParser(description="Commit Reviewer API")
        parser.add_argument("git_provider", choices=[p.value for p in GitProvider])
        parser.add_argument("ai_provider", choices=[p.value for p in AIProvider])
        args = parser.parse_args()
        return cls(
            git_provider=GitProvider(args.git_provider),
            ai_provider=AIProvider(args.ai_provider),
        )
