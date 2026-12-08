import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()  # finds .env in this folder or any parent


@dataclass(frozen=True)
class Settings:
    model: str = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5")
    max_tokens: int = int(os.getenv("MAX_TOKENS", "1024"))
    max_turns: int = int(os.getenv("MAX_TURNS", "20"))
    system_prompt: str = os.getenv("SYSTEM_PROMPT", "You are a helpful, concise assistant.")


settings = Settings()
