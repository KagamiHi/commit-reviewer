import httpx

from reviewer_api.diff import budget_diff
from reviewer_api.git.base import BaseGit
from reviewer_api.settings import settings

GITLAB_API = "https://gitlab.com/api/v4"


class GitLabClient(BaseGit):
    def __init__(self):
        self._client = httpx.AsyncClient(
            base_url=GITLAB_API,
            headers={"PRIVATE-TOKEN": settings.GITLAB_TOKEN},
        )

    async def fetch_commit_message(self, project_id: str, commit_sha: str) -> str:
        resp = await self._client.get(
            f"/projects/{project_id}/repository/commits/{commit_sha}",
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json().get("message", "").strip()

    async def fetch_commit_diff(self, project_id: str, commit_sha: str) -> str:
        resp = await self._client.get(
            f"/projects/{project_id}/repository/commits/{commit_sha}/diff",
            timeout=30,
        )
        resp.raise_for_status()
        files = self._parse_diff(resp.json())
        cfg = settings.PROVIDER_CONFIG
        diff_text, _ = budget_diff(files, cfg.model, cfg.max_prompt_tokens)
        return diff_text

    async def fetch_file(self, project_id: str, path: str, ref: str) -> str | None:
        import urllib.parse
        resp = await self._client.get(
            f"/projects/{project_id}/repository/files/{urllib.parse.quote(path, safe='')}/raw",
            params={"ref": ref},
            timeout=10,
        )
        if resp.status_code == 404:
            return None
        resp.raise_for_status()
        return resp.text

    async def post_commit_note(self, project_id: str, commit_sha: str, body: str) -> None:
        resp = await self._client.post(
            f"/projects/{project_id}/repository/commits/{commit_sha}/comments",
            json={"note": body},
            timeout=15,
        )
        resp.raise_for_status()

    def _parse_diff(self, data: list[dict]) -> list[tuple[str, str]]:
        files = []
        for d in data:
            if d.get("diff", "").startswith("Binary"):
                continue
            path = d.get("new_path") or d.get("old_path")
            files.append((path, f"--- {path}\n{d.get('diff', '')}"))
        if not files:
            raise ValueError("Empty diff")
        return files
