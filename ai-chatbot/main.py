import json
import logging
from pathlib import Path

from anthropic import APIError
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles

from . import llm
from .config import settings
from .memory import SessionStore
from .schemas import ChatRequest, ChatResponse

log = logging.getLogger("chatbot")
app = FastAPI(title="AI Chatbot")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000", "http://127.0.0.1:8000"],
    allow_methods=["*"],
    allow_headers=["*"],
)
store = SessionStore(settings.max_turns)
MODEL_ERROR = "The model request failed. Try again."


def _save_turn(sid: str, user_text: str, reply: str) -> None:
    if reply:
        store.add(sid, "user", user_text)
        store.add(sid, "assistant", reply)


def _sse(payload: dict) -> str:
    return f"data: {json.dumps(payload)}\n\n"


@app.get("/health")
def health():
    return {"status": "ok", "model": settings.model}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    messages = store.history(req.session_id) + [{"role": "user", "content": req.message}]
    try:
        reply = await llm.complete(messages)
    except APIError:
        log.exception("LLM error")
        raise HTTPException(status_code=502, detail=MODEL_ERROR)
    _save_turn(req.session_id, req.message, reply)
    return ChatResponse(session_id=req.session_id, reply=reply)


@app.post("/api/chat/stream")
async def chat_stream(req: ChatRequest):
    messages = store.history(req.session_id) + [{"role": "user", "content": req.message}]

    async def events():
        parts: list[str] = []
        try:
            async for text in llm.stream(messages):
                parts.append(text)
                yield _sse({"text": text})
        except APIError:
            log.exception("LLM stream error")
            yield _sse({"error": MODEL_ERROR})
            return
        _save_turn(req.session_id, req.message, "".join(parts))
        yield "data: [DONE]\n\n"

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.delete("/api/sessions/{session_id}", status_code=204)
def reset_session(session_id: str):
    store.clear(session_id)


FRONTEND = Path(__file__).resolve().parents[2] / "web-frontend"
if FRONTEND.exists():  # must be mounted last so it doesn't shadow /api
    app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="web")
