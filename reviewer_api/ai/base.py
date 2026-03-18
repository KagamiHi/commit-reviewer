import abc


class BaseLLM(abc.ABC):
    @abc.abstractmethod
    async def chat(self, messages: list[dict]) -> str:
        ...

    async def generate(self, prompt: str, *, system: str | None = None) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        return await self.chat(messages)
