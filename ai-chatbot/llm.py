from functools import lru_cache
from typing import AsyncIterator

from anthropic import AsyncAnthropic

from .config import settings


@lru_cache
def _client() -> AsyncAnthropic:
    return AsyncAnthropic()  # reads ANTHROPIC_API_KEY from the environment


def _params(messages: list[dict]) -> dict:
    return dict(
        model=settings.model,
        max_tokens=settings.max_tokens,
        system=settings.system_prompt,
        messages=messages,
    )


async def complete(messages: list[dict]) -> str:
    resp = await _client().messages.create(**_params(messages))
    return "".join(b.text for b in resp.content if b.type == "text")


async def stream(messages: list[dict]) -> AsyncIterator[str]:
    async with _client().messages.stream(**_params(messages)) as s:
        async for text in s.text_stream:
            yield text
