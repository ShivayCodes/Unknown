# AI Chatbot (Python + JavaScript + Java)

- `python-backend/`  FastAPI server: sessions, streaming (SSE), Anthropic API calls
- `web-frontend/`    JavaScript chat UI, served by the backend at http://localhost:8000
- `java-client/`     Java 17 command-line client for the same API

## Run
1. `cp .env.example .env` and set `ANTHROPIC_API_KEY`
2. Backend:
   cd python-backend && python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload
3. Browser: open http://localhost:8000
4. Java client (second terminal): cd java-client && mvn -q compile exec:java
5. Tests: cd python-backend && pytest

## API
POST /api/chat            {session_id, message} -> {session_id, reply}
POST /api/chat/stream     same body, Server-Sent Events: data: {"text": "..."} ... data: [DONE]
DELETE /api/sessions/{id} clear history
GET  /health
