import json
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles

from . import llm
from .config import settings
from .memory import memory
from .schemas import ChatRequest, ChatResponse, ResetRequest, ResetResponse


app = FastAPI(title="AI Chatbot", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _session_id(requested: str | None) -> str:
    return requested or str(uuid.uuid4())


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    session_id = _session_id(request.session_id)
    await memory.add(session_id, "user", request.message)
    history = await memory.get(session_id)
    try:
        reply = await llm.generate_reply(history)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    await memory.add(session_id, "assistant", reply)
    return ChatResponse(reply=reply, session_id=session_id)


@app.post("/api/chat/stream")
async def chat_stream(request: ChatRequest) -> StreamingResponse:
    session_id = _session_id(request.session_id)
    await memory.add(session_id, "user", request.message)
    history = await memory.get(session_id)

    async def events():
        reply_parts: list[str] = []
        try:
            async for chunk in llm.stream_reply(history):
                reply_parts.append(chunk)
                yield f"event: message\ndata: {json.dumps(chunk)}\n\n"
        except Exception as exc:
            yield f"event: error\ndata: {json.dumps(str(exc))}\n\n"
            return

        await memory.add(session_id, "assistant", "".join(reply_parts))
        yield f"event: done\ndata: {json.dumps({'session_id': session_id})}\n\n"

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.post("/api/reset", response_model=ResetResponse)
async def reset(request: ResetRequest) -> ResetResponse:
    await memory.reset(request.session_id)
    return ResetResponse(session_id=request.session_id)


web_dir = Path(__file__).resolve().parents[2] / "web-frontend"
if web_dir.is_dir():
    app.mount("/", StaticFiles(directory=str(web_dir), html=True), name="web")
