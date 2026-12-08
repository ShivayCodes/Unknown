import anthropic

from .config import settings


def _client() -> anthropic.AsyncAnthropic:
    if not settings.anthropic_api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not configured. Copy .env.example to .env and add your API key."
        )
    return anthropic.AsyncAnthropic(
        api_key=settings.anthropic_api_key,
        timeout=settings.anthropic_timeout_seconds,
    )


async def generate_reply(messages: list[dict[str, str]]) -> str:
    client = _client()
    response = await client.messages.create(
        model=settings.anthropic_model,
        max_tokens=settings.anthropic_max_tokens,
        messages=messages,
    )
    return "".join(
        block.text for block in response.content if block.type == "text"
    )


async def stream_reply(messages: list[dict[str, str]]):
    client = _client()
    async with client.messages.stream(
        model=settings.anthropic_model,
        max_tokens=settings.anthropic_max_tokens,
        messages=messages,
    ) as stream:
        async for text in stream.text_stream:
            yield text
