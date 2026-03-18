import asyncio
import tomllib
from pathlib import Path

from jinja2 import Template

from reviewer_api.ai.base import BaseLLM
from reviewer_api.git.base import BaseGit

_prompts_path = Path(__file__).parent / "prompts" / "review.toml"
with open(_prompts_path, "rb") as _f:
    _prompts = tomllib.load(_f)

_system_template = Template(_prompts["system"]["template"])
_stack_detection_template = Template(_prompts["stack_detection"]["template"])
_convention = _prompts["convention"]["rules"].strip()
_commit_message_review_template = Template(_prompts["commit_message_review"]["template"])
_code_review = Template(_prompts["code_review"]["template"]).render().strip()

_STACK_FILES = [
    "pyproject.toml",
    "requirements.txt",
    "package.json",
    "Dockerfile",
    "docker-compose.yaml",
    "go.mod",
    "Gemfile",
    "pom.xml",
]


class ReviewPipeline:
    def __init__(self, git: BaseGit, llm: BaseLLM) -> None:
        self._git = git
        self._llm = llm

    async def _detect_stack(self, project_id: str, ref: str) -> str:
        contents = await asyncio.gather(
            *[self._git.fetch_file(project_id, path, ref) for path in _STACK_FILES]
        )
        files_text = "\n\n".join(
            f"=== {path} ===\n{content}"
            for path, content in zip(_STACK_FILES, contents)
            if content
        )
        if not files_text:
            return "Stack unknown."
        return await self._llm.generate(_stack_detection_template.render(files=files_text))

    async def run(self, project_id: str, commit_sha: str) -> None:
        commit_message, diff, stack = await asyncio.gather(
            self._git.fetch_commit_message(project_id, commit_sha),
            self._git.fetch_commit_diff(project_id, commit_sha),
            self._detect_stack(project_id, commit_sha),
        )

        system = _system_template.render(stack=stack).strip()

        messages: list[dict] = [
            {"role": "system", "content": system},
            {"role": "user", "content": _commit_message_review_template.render(
                message=commit_message, diff=diff, convention=_convention
            )},
        ]

        title_review = await self._llm.chat(messages)

        messages += [
            {"role": "assistant", "content": title_review},
            {"role": "user", "content": _code_review},
        ]

        code_review = await self._llm.chat(messages)

        note = f"{title_review}\n\n---\n\n{code_review}"
        await self._git.post_commit_note(project_id, commit_sha, note)
