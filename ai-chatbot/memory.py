from collections import defaultdict
from threading import Lock


class SessionStore:
    """In-memory conversation history. Swap for Redis or a database in production."""

    def __init__(self, max_turns: int):
        self._data: dict[str, list[dict]] = defaultdict(list)
        self._max_messages = max_turns * 2
        self._lock = Lock()

    def history(self, session_id: str) -> list[dict]:
        with self._lock:
            return list(self._data[session_id])

    def add(self, session_id: str, role: str, content: str) -> None:
        with self._lock:
            msgs = self._data[session_id]
            msgs.append({"role": role, "content": content})
            del msgs[: -self._max_messages]
            while msgs and msgs[0]["role"] != "user":  # history must start with a user turn
                msgs.pop(0)

    def clear(self, session_id: str) -> None:
        with self._lock:
            self._data.pop(session_id, None)
