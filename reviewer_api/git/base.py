import abc


class BaseGit(abc.ABC):
    @abc.abstractmethod
    async def fetch_commit_message(self, project_id: str, commit_sha: str) -> str:
        ...

    @abc.abstractmethod
    async def fetch_commit_diff(self, project_id: str, commit_sha: str) -> str:
        ...

    @abc.abstractmethod
    async def fetch_file(self, project_id: str, path: str, ref: str) -> str | None:
        ...

    @abc.abstractmethod
    async def post_commit_note(self, project_id: str, commit_sha: str, body: str) -> None:
        ...
