import base64

import httpx

from reviewer_api.diff import budget_diff
from reviewer_api.git.base import BaseGit
from reviewer_api.settings import settings

GITHUB_API = "https://api.github.com"


class GitHubClient(BaseGit):
    def __init__(self):
        self._client = httpx.AsyncClient(
            base_url=GITHUB_API,
            headers={
                "Authorization": f"Bearer {settings.GITHUB_TOKEN}",
                "X-GitHub-Api-Version": "2022-11-28",
            },
        )

    async def fetch_commit_message(self, project_id: str, commit_sha: str) -> str:
        resp = await self._client.get(
            f"/repos/{project_id}/commits/{commit_sha}",
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()["commit"]["message"].strip()

    async def fetch_commit_diff(self, project_id: str, commit_sha: str) -> str:
        resp = await self._client.get(
            f"/repos/{project_id}/commits/{commit_sha}",
            headers={"Accept": "application/vnd.github.diff"},
            timeout=30,
        )
        resp.raise_for_status()
        files = self._parse_diff(resp.text)
        cfg = settings.PROVIDER_CONFIG
        diff_text, _ = budget_diff(files, cfg.model, cfg.max_prompt_tokens)
        return diff_text

    async def fetch_file(self, project_id: str, path: str, ref: str) -> str | None:
        resp = await self._client.get(
            f"/repos/{project_id}/contents/{path}",
            params={"ref": ref},
            timeout=10,
        )
        if resp.status_code == 404:
            return None
        resp.raise_for_status()
        content = resp.json().get("content", "")
        return base64.b64decode(content).decode("utf-8", errors="ignore")

    async def post_commit_note(self, project_id: str, commit_sha: str, body: str) -> None:
        resp = await self._client.post(
            f"/repos/{project_id}/commits/{commit_sha}/comments",
            json={"body": body},
            timeout=15,
        )
        resp.raise_for_status()

    def _parse_diff(self, raw: str) -> list[tuple[str, str]]:
        files: list[tuple[str, str]] = []
        current_path: str | None = None
        current_lines: list[str] = []

        for line in raw.splitlines(keepends=True):
            if line.startswith("diff --git"):
                if current_path and current_lines:
                    files.append((current_path, "".join(current_lines)))
                current_lines = [line]
                current_path = None
            elif line.startswith("+++ b/") and current_path is None:
                current_path = line[6:].strip()
                current_lines.append(line)
            else:
                current_lines.append(line)

        if current_path and current_lines:
            files.append((current_path, "".join(current_lines)))

        if not files:
            raise ValueError("Empty diff")
        return files
