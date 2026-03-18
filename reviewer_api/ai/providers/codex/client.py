import asyncio
import shutil

from reviewer_api.ai.base import BaseLLM
from reviewer_api.settings import settings


class CodexLLM(BaseLLM):
    def __init__(self):
        self._path = shutil.which("codex")
        if not self._path:
            raise RuntimeError("Codex CLI is not available on PATH")
        self._timeout: int = settings.PROVIDER_CONFIG.timeout

    async def chat(self, messages: list[dict]) -> str:
        parts = [m["content"] for m in messages if m["role"] != "system"]
        system = next((m["content"] for m in messages if m["role"] == "system"), None)
        return await self.generate("\n\n".join(parts), system=system)

    async def generate(self, prompt: str, *, system: str | None = None) -> str:
        full_prompt = f"{system}\n\n{prompt}" if system else prompt
        cmd = [self._path, "exec", full_prompt]
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=self._timeout)
        except asyncio.TimeoutError:
            proc.kill()
            raise TimeoutError("Codex generation timed out")
        if proc.returncode != 0:
            raise RuntimeError(stderr.decode().strip() or "Codex generation failed")
        return stdout.decode().strip()
