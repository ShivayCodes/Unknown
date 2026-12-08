# AI Chatbot

A complete local AI chatbot with a FastAPI + Anthropic backend, browser UI, and Java 17 CLI client.

## Project layout

- `python-backend/` - API, session memory, Anthropic integration, and tests
- `web-frontend/` - responsive light/dark chat interface
- `java-client/` - command-line HTTP/SSE client

## Setup

1. Copy the environment template:

   ```bash
   cp .env.example python-backend/.env
   ```

2. Add your Anthropic API key to `python-backend/.env`.

3. Install and start the backend:

   ```bash
   cd python-backend
   python -m pip install -r requirements.txt
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

4. Open `http://localhost:8000`.

## API

| Method | Route | Description |
|---|---|---|
| `GET` | `/health` | Service health |
| `POST` | `/api/chat` | Return a complete reply |
| `POST` | `/api/chat/stream` | Stream an SSE reply |
| `POST` | `/api/reset` | Clear a session's history |

The chat request body is:

```json
{"message":"Hello","session_id":"optional-session-id"}
```

Streaming uses SSE events named `message`, `done`, and `error`.

## Tests

```bash
cd python-backend
pytest
```

Tests mock the model and do not make Anthropic network calls.

## Java CLI

From the repository root:

```bash
cd java-client
mvn package
java -jar target/ai-chatbot-java-client-1.0-SNAPSHOT.jar
```

Set a custom backend URL with `CHAT_BACKEND_URL`, for example:

```bash
CHAT_BACKEND_URL=http://localhost:8000 java -jar target/ai-chatbot-java-client-1.0-SNAPSHOT.jar
```

The CLI supports `/reset` and `/exit`.
