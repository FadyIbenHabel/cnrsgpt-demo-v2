const chat = document.getElementById("chat");
const input = document.getElementById("userInput");
const btn = document.getElementById("sendBtn");
const spinner = document.getElementById("spinner");

function addMsg(text, who="bot", sources=[]) {
  const wrap = document.createElement("div");
  wrap.className = `msg ${who}`;
  const p = document.createElement("p");
  p.textContent = text;
  wrap.appendChild(p);
  if (sources.length && who === "bot") {
    const ul = document.createElement("ul");
    ul.className = "sources";
    sources.forEach((s) => {
      const li = document.createElement("li");
      const a = document.createElement("a");
      a.href = s.link || "#";
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.textContent = s.title || "Source";
      li.appendChild(a);
      ul.appendChild(li);
    });
    wrap.appendChild(ul);
  }
  chat.appendChild(wrap);
  chat.scrollTop = chat.scrollHeight;
}

function setLoading(on) {
  btn.disabled = on;
  input.disabled = on;
  spinner.style.display = on ? "inline-block" : "none";
  chat.setAttribute("aria-busy", on ? "true" : "false");
}

async function sendQuery() {
  const q = input.value.trim();
  if (!q) return;
  addMsg(q, "user");
  input.value = "";
  setLoading(true);
  try {
    const res = await fetch("/query", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({ text: q }),
    });
    const data = await res.json();
    if (res.ok) {
      addMsg(data.response || "(réponse vide)", "bot", data.sources || []);
    } else {
      addMsg("❗ Service indisponible. Mode démo prêt si besoin.\n" + (data.message || ""), "bot");
    }
  } catch (e) {
    addMsg("❗ Erreur réseau. Mode démo prêt si besoin.", "bot");
  } finally {
    setLoading(false);
  }
}

btn.addEventListener("click", sendQuery);
input.addEventListener("keypress", (e) => { if (e.key === "Enter") sendQuery(); });

document.querySelectorAll(".pill").forEach(p => {
  p.addEventListener("click", () => {
    input.value = p.dataset.suggest || p.textContent;
    input.focus();
  });
});
