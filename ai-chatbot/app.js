// Same-origin by default (FastAPI serves this folder). If you host the page
// elsewhere, set API to the backend URL, e.g. "http://localhost:8000".
const API = "";

const log = document.getElementById("log");
const form = document.getElementById("form");
const input = document.getElementById("input");
const sendBtn = document.getElementById("send");
const resetBtn = document.getElementById("reset");

let sid = sessionStorage.getItem("sid");
if (!sid) { sid = crypto.randomUUID(); sessionStorage.setItem("sid", sid); }

function addMsg(role, text = "") {
  log.querySelector(".empty")?.remove();
  const el = document.createElement("div");
  el.className = `msg ${role}`;
  el.textContent = text;           // textContent, never innerHTML: model output is untrusted
  log.append(el);
  log.scrollTop = log.scrollHeight;
  return el;
}

function setBusy(busy) {
  sendBtn.disabled = busy;
  input.disabled = busy;
  if (!busy) input.focus();
}

async function send(text) {
  addMsg("user", text);
  const bot = addMsg("bot", "…");
  setBusy(true);
  try {
    const res = await fetch(`${API}/api/chat/stream`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sid, message: text }),
    });
    if (!res.ok) throw new Error(`Request failed (${res.status}). Check the backend is running.`);

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buf = "", out = "";
    bot.textContent = "";
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      buf += decoder.decode(value, { stream: true });
      const events = buf.split("\n\n");
      buf = events.pop();           // keep the incomplete tail
      for (const ev of events) {
        if (!ev.startsWith("data: ")) continue;
        const data = ev.slice(6);
        if (data === "[DONE]") continue;
        const msg = JSON.parse(data);
        if (msg.error) throw new Error(msg.error);
        out += msg.text;
        bot.textContent = out;
        log.scrollTop = log.scrollHeight;
      }
    }
  } catch (err) {
    bot.classList.add("error");
    bot.textContent = err.message;
  } finally {
    setBusy(false);
  }
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!text) return;
  input.value = "";
  send(text);
});

input.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); }
});

resetBtn.addEventListener("click", async () => {
  await fetch(`${API}/api/sessions/${sid}`, { method: "DELETE" }).catch(() => {});
  log.innerHTML = '<p class="empty">Ask anything to get started.</p>';
});
