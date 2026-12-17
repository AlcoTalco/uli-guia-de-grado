const form = document.querySelector("#composer");
const input = document.querySelector("#message");
const send = document.querySelector("#send");
const restart = document.querySelector("#restart");
const log = document.querySelector("#chat-log");
const welcome = document.querySelector("#welcome");
const modelState = document.querySelector("#model-state");
let context = null;
let activeRequest = null;

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text) node.textContent = text;
  return node;
}

function appendMessage(role, title, message) {
  const row = element("article", "message " + role);
  const label = element("span", "speaker", title);
  const bubble = element("div", "bubble");
  if (role === "assistant") {
    const avatar = element("span", "avatar message-avatar", "🦊");
    avatar.setAttribute("aria-hidden", "true");
    row.append(avatar);
  }
  if (message) bubble.append(element("p", "", message));
  const column = element("div", "message-column");
  column.append(label, bubble);
  row.append(column);
  log.append(row);
  log.scrollTop = log.scrollHeight;
  return { row, bubble };
}

function showAnswer(data) {
  const { bubble } = appendMessage("assistant", "Uli");
  for (const block of data.blocks) {
    const fragment = element("section", "answer");
    fragment.append(element("h3", "", block.title));
    if (block.badge) fragment.append(element("span", "evidence", block.badge));
    fragment.append(element("p", "", block.text));
    bubble.append(fragment);
  }
  if (data.sources.length) {
    const sources = element("div", "answer-sources");
    sources.append(element("span", "sources-label", "Fuentes"));
    for (const source of data.sources) {
      const link = element("a", "", source.title + " ↗");
      link.href = source.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      sources.append(link);
    }
    bubble.append(sources);
  }
  bubble.closest(".message").scrollIntoView({ block: "start" });
}

function changeBusy(isBusy) {
  send.disabled = isBusy;
  form.setAttribute("aria-busy", String(isBusy));
  modelState.classList.toggle("busy", isBusy);
}

async function ask(question) {
  if (!question || activeRequest) return;
  const controller = new AbortController();
  activeRequest = controller;
  input.value = "";
  changeBusy(true);
  welcome.hidden = true;
  appendMessage("user", "Tú", question);
  const waiting = appendMessage("assistant", "Uli", "Consultando…");
  waiting.row.classList.add("waiting");
  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: question, context }),
      signal: controller.signal,
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Intenta enviar la consulta otra vez.");
    if (controller !== activeRequest) return;
    waiting.row.remove();
    if (data.status === "answered") context = data.context;
    showAnswer(data);
  } catch (error) {
    if (controller !== activeRequest) return;
    waiting.row.remove();
    appendMessage("assistant", "Uli", error instanceof TypeError ? "La conexión local se interrumpió. Revisa que Uli esté abierto y vuelve a enviar tu pregunta." : error.message);
  } finally {
    if (controller === activeRequest) {
      activeRequest = null;
      changeBusy(false);
    }
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  ask(input.value.trim());
});

input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    form.requestSubmit();
  }
});

document.addEventListener("click", (event) => {
  const shortcut = event.target.closest("[data-question]");
  if (!shortcut) return;
  ask(shortcut.dataset.question);
  if (window.matchMedia("(max-width: 840px)").matches) {
    document.querySelector(".chat-card").scrollIntoView({ behavior: "smooth", block: "start" });
  }
});

restart.addEventListener("click", () => {
  if (activeRequest) activeRequest.abort();
  activeRequest = null;
  context = null;
  changeBusy(false);
  for (const message of log.querySelectorAll(".message")) message.remove();
  welcome.hidden = false;
  input.value = "";
  input.focus();
});

const smallScreen = window.matchMedia("(max-width: 840px)");
function setPanels() {
  for (const panel of document.querySelectorAll("[data-responsive]")) panel.open = !smallScreen.matches;
}
setPanels();
smallScreen.addEventListener("change", setPanels);
