import asyncio
from collections import OrderedDict

from .config import settings


class ConversationMemory:
    def __init__(self, max_messages: int = 40, max_sessions: int = 1_000):
        self.max_messages = max_messages
        self.max_sessions = max_sessions
        self._sessions: OrderedDict[str, list[dict[str, str]]] = OrderedDict()
        self._lock = asyncio.Lock()

    async def get(self, session_id: str) -> list[dict[str, str]]:
        async with self._lock:
            messages = self._sessions.get(session_id)
            if messages is None:
                return []
            self._sessions.move_to_end(session_id)
            return list(messages)

    async def add(self, session_id: str, role: str, content: str) -> None:
        async with self._lock:
            messages = self._sessions.setdefault(session_id, [])
            messages.append({"role": role, "content": content})
            if len(messages) > self.max_messages:
                del messages[: len(messages) - self.max_messages]
            self._sessions.move_to_end(session_id)

            while len(self._sessions) > self.max_sessions:
                self._sessions.popitem(last=False)

    async def reset(self, session_id: str) -> None:
        async with self._lock:
            self._sessions.pop(session_id, None)


memory = ConversationMemory(max_messages=settings.max_history_messages)
