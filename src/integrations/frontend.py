"""Master AI Workspace — Admin panel + Public per-bot chat pages."""
from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter()

# ============================================================
# SHARED CSS + JS HELPERS
# ============================================================
COMMON_HEAD = """<!DOCTYPE html>
<html lang="hi">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>{title}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    min-height: 100vh; display: flex; justify-content: center; align-items: center;
    padding: 14px;
  }}
  .container {{
    width: 100%; max-width: 800px; background: #fff; border-radius: 18px;
    box-shadow: 0 20px 60px rgba(0,0,0,0.25); display: flex; flex-direction: column;
    height: 90vh; max-height: 840px; overflow: hidden;
  }}
  .header {{
    background: linear-gradient(135deg, #4f46e5, #7c3aed); color: #fff;
    padding: 14px 18px; display: flex; align-items: center; justify-content: space-between;
    gap: 8px; flex-wrap: wrap;
  }}
  .header h1 {{ font-size: 1.05rem; font-weight: 600; white-space: nowrap; }}
  .header-right {{ display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }}
  .header select {{
    background: rgba(255,255,255,0.22); color: #fff; border: 1px solid rgba(255,255,255,0.4);
    padding: 6px 10px; border-radius: 8px; font-size: 0.82rem; outline: none; cursor: pointer;
    max-width: 180px;
  }}
  .header select option {{ color: #111; }}
  .icon-btn {{
    background: rgba(255,255,255,0.22); color: #fff; border: 1px solid rgba(255,255,255,0.4);
    padding: 7px 11px; border-radius: 8px; font-size: 0.82rem; cursor: pointer;
    font-weight: 600; transition: background .2s; white-space: nowrap;
  }}
  .icon-btn:hover {{ background: rgba(255,255,255,0.35); }}
  .icon-btn.danger {{ background: rgba(239,68,68,0.6); border-color: rgba(239,68,68,0.8); }}
  .icon-btn.danger:hover {{ background: rgba(239,68,68,0.85); }}
  .chat-box {{
    flex: 1; overflow-y: auto; padding: 18px; background: #f7f8fc;
    display: flex; flex-direction: column; gap: 10px;
  }}
  .msg {{ max-width: 82%; padding: 11px 15px; border-radius: 15px; line-height: 1.5;
         font-size: 0.92rem; white-space: pre-wrap; word-wrap: break-word; }}
  .msg.user {{ align-self: flex-end; background: #4f46e5; color: #fff; border-bottom-right-radius: 4px; }}
  .msg.bot {{ align-self: flex-start; background: #fff; color: #1f2937; border: 1px solid #e5e7eb; border-bottom-left-radius: 4px; }}
  .msg.typing {{ align-self: flex-start; color: #6b7280; font-style: italic; background: #fff; border: 1px solid #e5e7eb; }}
  .msg.error {{ background: #fee2e2; border-color: #ef4444; color: #991b1b; }}
  .input-area {{
    display: flex; padding: 12px; background: #fff; border-top: 1px solid #e5e7eb; gap: 8px;
  }}
  .input-area input {{
    flex: 1; padding: 12px 14px; border: 1px solid #d1d5db; border-radius: 12px;
    font-size: 0.92rem; outline: none; transition: border .2s;
  }}
  .input-area input:focus {{ border-color: #4f46e5; }}
  .input-area button {{
    padding: 12px 20px; background: #4f46e5; color: #fff; border: none;
    border-radius: 12px; font-weight: 600; cursor: pointer; transition: background .2s;
  }}
  .input-area button:hover {{ background: #4338ca; }}
  .input-area button:disabled {{ opacity: 0.5; cursor: not-allowed; }}
  .modal-overlay {{
    display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.5);
    z-index: 100; justify-content: center; align-items: center; padding: 16px;
    overflow-y: auto;
  }}
  .modal-overlay.active {{ display: flex; }}
  .modal {{
    background: #fff; border-radius: 16px; width: 100%; max-width: 620px;
    max-height: 92vh; display: flex; flex-direction: column; overflow: hidden;
    box-shadow: 0 25px 80px rgba(0,0,0,0.35);
  }}
  .modal-header {{
    padding: 16px 20px; background: #4f46e5; color: #fff;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .modal-header h2 {{ font-size: 1rem; font-weight: 600; }}
  .close-btn {{
    background: transparent; border: none; color: #fff; font-size: 1.5rem;
    cursor: pointer; line-height: 1;
  }}
  .modal-body {{ padding: 18px 20px; overflow-y: auto; flex: 1; }}
  .form-row {{ margin-bottom: 12px; }}
  .form-row label {{
    display: block; font-size: 0.82rem; font-weight: 600;
    color: #374151; margin-bottom: 4px;
  }}
  .form-row input, .form-row select, .form-row textarea {{
    width: 100%; padding: 9px 12px; border: 1px solid #d1d5db;
    border-radius: 8px; font-size: 0.88rem; font-family: inherit;
    outline: none; transition: border .2s;
  }}
  .form-row input:focus, .form-row select:focus, .form-row textarea:focus {{ border-color: #4f46e5; }}
  .form-row textarea {{ min-height: 68px; resize: vertical; }}
  .form-hint {{ font-size: 0.75rem; color: #6b7280; margin-top: 3px; }}
  .form-cols {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
  .modal-footer {{
    padding: 12px 20px; background: #f9fafb; border-top: 1px solid #e5e7eb;
    display: flex; justify-content: flex-end; gap: 8px; flex-wrap: wrap;
  }}
  .btn-primary {{
    padding: 10px 20px; background: #4f46e5; color: #fff; border: none;
    border-radius: 8px; font-weight: 600; cursor: pointer; font-size: 0.88rem;
  }}
  .btn-primary:hover {{ background: #4338ca; }}
  .btn-primary:disabled {{ opacity: 0.5; cursor: not-allowed; }}
  .btn-secondary {{
    padding: 10px 20px; background: #e5e7eb; color: #111827; border: none;
    border-radius: 8px; font-weight: 600; cursor: pointer; font-size: 0.88rem;
  }}
  .btn-secondary:hover {{ background: #d1d5db; }}
  .toast {{
    position: fixed; top: 20px; left: 50%; transform: translateX(-50%);
    background: #111827; color: #fff; padding: 10px 20px; border-radius: 10px;
    font-size: 0.85rem; z-index: 200; opacity: 0; transition: opacity .3s;
    pointer-events: none; max-width: 90%;
  }}
  .toast.show {{ opacity: 1; }}
</style>
</head>
<body>
"""

# ============================================================
# ADMIN PAGE
# ============================================================
ADMIN_PAGE = COMMON_HEAD.format(title="Master AI · Admin") + """
<div class="container">
  <div class="header">
    <h1>🔐 Master AI · Admin</h1>
    <div class="header-right">
      <select id="botSelect" title="Choose bot"></select>
      <button class="icon-btn" id="btnNewBot" title="Create new bot">➕</button>
      <button class="icon-btn" id="btnMemory" title="Add memory">🧠</button>
      <button class="icon-btn" id="btnEmbed" title="Embed code">🔗</button>
      <button class="icon-btn" id="btnDelete" title="Delete current bot">🗑️</button>
      <button class="icon-btn" id="btnLogout" title="Logout">🚪</button>
    </div>
  </div>
  <div class="chat-box" id="chatBox"></div>
  <div class="input-area">
    <input id="msgInput" type="text" placeholder="बॉट से टेस्ट मैसेज लिखें..." autocomplete="off"/>
    <button id="sendBtn">भेजें</button>
  </div>
</div>

<!-- CREATE BOT MODAL -->
<div class="modal-overlay" id="newBotModal">
  <div class="modal">
    <div class="modal-header">
      <h2>➕ नया चैटबॉट बनाएँ</h2>
      <button class="close-btn" data-close="newBotModal">×</button>
    </div>
    <div class="modal-body">
      <div class="form-cols">
        <div class="form-row">
          <label>Bot ID *</label>
          <input id="nb_id" placeholder="ram_store" />
          <div class="form-hint">letters, digits, underscore (3-50)</div>
        </div>
        <div class="form-row">
          <label>नाम *</label>
          <input id="nb_name" placeholder="Ram Store" />
        </div>
      </div>
      <div class="form-cols">
        <div class="form-row">
          <label>क्षेत्र / Domain</label>
          <input id="nb_domain" placeholder="E-Commerce" />
        </div>
        <div class="form-row">
          <label>भाषा</label>
          <select id="nb_lang">
            <option value="Hindi">हिंदी</option>
            <option value="English">English</option>
            <option value="Hinglish">Hinglish</option>
          </select>
        </div>
      </div>
      <div class="form-row">
        <label>AI Provider *</label>
        <select id="nb_provider_choice">
          <option value="1">OpenRouter (recommended)</option>
          <option value="2">Google Gemini</option>
          <option value="3">OpenAI (GPT)</option>
          <option value="4">Anthropic Claude</option>
          <option value="5">Groq (fast)</option>
          <option value="6">Ollama (local, no key)</option>
          <option value="7">कस्टम</option>
        </select>
      </div>
      <div class="form-cols">
        <div class="form-row">
          <label>Base URL</label>
          <input id="nb_base_url" />
        </div>
        <div class="form-row">
          <label>Model</label>
          <input id="nb_model" />
        </div>
      </div>
      <div class="form-cols">
        <div class="form-row">
          <label>API Key Env Var नाम</label>
          <input id="nb_env" placeholder="OPENROUTER_API_KEY" />
        </div>
        <div class="form-row">
          <label>अपनी API Key (इस bot के लिए)</label>
          <input id="nb_api_key" type="password" placeholder="sk-or-... (खाली छोड़ सकते हैं)" />
        </div>
      </div>
      <div class="form-row">
        <label>System Prompt</label>
        <textarea id="nb_prompt" placeholder="तुम एक सहायक AI हो..."></textarea>
      </div>
      <div class="form-row">
        <button class="btn-secondary" id="btnAutoPrompt" type="button">✨ AI से System Prompt बनवाएँ</button>
      </div>
    </div>
    <div class="modal-footer">
      <button class="btn-secondary" data-close="newBotModal">रद्द करें</button>
      <button class="btn-primary" id="btnCreateBot">बॉट बनाएँ</button>
    </div>
  </div>
</div>

<!-- MEMORY MODAL -->
<div class="modal-overlay" id="memoryModal">
  <div class="modal">
    <div class="modal-header">
      <h2>🧠 Vector Memory जोड़ें</h2>
      <button class="close-btn" data-close="memoryModal">×</button>
    </div>
    <div class="modal-body">
      <div class="form-row">
        <label>Bot</label>
        <div style="padding:8px 12px; background:#f3f4f6; border-radius:8px; font-size:0.88rem;" id="mem_bot_id">—</div>
      </div>
      <div class="form-row">
        <label>ज्ञान / टेक्स्ट (हर लाइन एक chunk)</label>
        <textarea id="mem_texts" style="min-height:120px;"></textarea>
      </div>
    </div>
    <div class="modal-footer">
      <button class="btn-secondary" data-close="memoryModal">रद्द करें</button>
      <button class="btn-primary" id="btnAddMemory">Memory में जोड़ें</button>
    </div>
  </div>
</div>

<!-- EMBED CODE MODAL -->
<div class="modal-overlay" id="embedModal">
  <div class="modal">
    <div class="modal-header">
      <h2>🔗 वेबसाइट पर लगाने का कोड</h2>
      <button class="close-btn" data-close="embedModal">×</button>
    </div>
    <div class="modal-body">
      <div class="form-hint" style="margin-bottom:8px;">
        नीचे दो तरीके दिए गए हैं। जो पसंद आए उसे कॉपी करके अपनी वेबसाइट के <b>&lt;/body&gt;</b> से ठीक पहले पेस्ट करें।
      </div>
      <div class="form-row">
        <label>1) पब्लिक चैट लिंक (सीधे शेयर करने के लिए)</label>
        <input id="embed_link" readonly style="background:#f3f4f6;"/>
      </div>
      <div class="form-row">
        <label>2) साधारण Iframe बॉक्स (पेज के अंदर दिखेगा)</label>
        <textarea id="embed_code" readonly style="min-height:100px;font-family:monospace;font-size:0.78rem;"></textarea>
      </div>
      <div class="form-row">
        <label>3) Floating 💬 बटन (कोने में तैरता बटन — सबसे लोकप्रिय)</label>
        <textarea id="embed_code_floating" readonly style="min-height:200px;font-family:monospace;font-size:0.72rem;"></textarea>
      </div>
    </div>
    <div class="modal-footer">
      <button class="btn-secondary" data-close="embedModal">बंद करें</button>
      <button class="btn-primary" id="btnCopyIframe">Iframe कॉपी</button>
      <button class="btn-primary" id="btnCopyFloating">Floating कॉपी</button>
    </div>
  </div>
</div>

<div class="toast" id="toast"></div>

<script>
let API_KEY = localStorage.getItem("api_key") || "";
const state = { bots: [], currentBot: "", history: {} };
const $ = (id) => document.getElementById(id);
const chatBox = $("chatBox"), msgInput = $("msgInput"),
      sendBtn = $("sendBtn"), botSelect = $("botSelect");

const PRESETS = {
  "1": { provider: "openai_compatible", url: "https://openrouter.ai/api/v1/chat/completions", env: "OPENROUTER_API_KEY", model: "google/gemini-2.0-flash-001" },
  "2": { provider: "gemini", url: "https://generativelanguage.googleapis.com/v1beta", env: "GEMINI_API_KEY", model: "gemini-2.5-flash" },
  "3": { provider: "openai_compatible", url: "https://api.openai.com/v1/chat/completions", env: "OPENAI_API_KEY", model: "gpt-4o-mini" },
  "4": { provider: "anthropic", url: "https://api.anthropic.com/v1/messages", env: "ANTHROPIC_API_KEY", model: "claude-3-5-sonnet-latest" },
  "5": { provider: "openai_compatible", url: "https://api.groq.com/openai/v1/chat/completions", env: "GROQ_API_KEY", model: "llama-3.3-70b-versatile" },
  "6": { provider: "ollama", url: "http://localhost:11434", env: "", model: "llama3.2" },
  "7": { provider: "openai_compatible", url: "", env: "", model: "" },
};

function toast(msg, ms = 3000) {
  const t = $("toast"); if (!t) { alert(msg); return; }
  t.textContent = msg; t.classList.add("show");
  setTimeout(() => t.classList.remove("show"), ms);
}
function headers(extra = {}) {
  const h = Object.assign({ "Content-Type": "application/json" }, extra);
  if (API_KEY) h["X-API-Key"] = API_KEY;
  return h;
}
function addMsg(text, cls) {
  const div = document.createElement("div");
  div.className = "msg " + cls; div.textContent = text;
  chatBox.appendChild(div); chatBox.scrollTop = chatBox.scrollHeight;
  return div;
}
function openModal(id) { $(id).classList.add("active"); }
function closeModal(id) { $(id).classList.remove("active"); }
document.querySelectorAll("[data-close]").forEach(b => {
  b.addEventListener("click", () => closeModal(b.getAttribute("data-close")));
});

function promptForKey(reason) {
  const k = prompt(reason + "\\n\\nअपनी API_AUTH_KEY डालें:");
  if (k && k.trim()) {
    API_KEY = k.trim();
    localStorage.setItem("api_key", API_KEY);
    return true;
  }
  return false;
}

async function loadBots(isRetry = false) {
  try {
    const res = await fetch("/bots", { headers: headers() });
    if (res.status === 401) {
      if (!isRetry && promptForKey("🔒 Admin API Key ज़रूरी है।")) return loadBots(true);
      throw new Error("API Key गलत या सेट नहीं है");
    }
    if (!res.ok) throw new Error("HTTP " + res.status);
    const data = await res.json();
    state.bots = data.bots || [];
    botSelect.innerHTML = "";
    state.bots.forEach(b => {
      const opt = document.createElement("option");
      opt.value = b.id;
      opt.textContent = `${b.name} · ${b.domain}`;
      botSelect.appendChild(opt);
    });
    if (state.bots.length) {
      if (!state.bots.find(b => b.id === state.currentBot))
        state.currentBot = state.bots[0].id;
      botSelect.value = state.currentBot;
    }
    renderChat();
  } catch (e) {
    toast("बॉट्स लोड नहीं हो पाए: " + e.message);
  }
}

function renderChat() {
  chatBox.innerHTML = "";
  const h = state.history[state.currentBot] || [];
  if (!h.length) addMsg("नमस्ते Admin! किसी बॉट से टेस्ट चैट करें या नया बनाएँ।", "bot");
  else h.forEach(m => addMsg(m.content, m.role === "user" ? "user" : "bot"));
}

botSelect.addEventListener("change", () => {
  state.currentBot = botSelect.value;
  renderChat();
});

async function sendMessage() {
  const text = msgInput.value.trim();
  if (!text) return;
  addMsg(text, "user");
  msgInput.value = ""; sendBtn.disabled = true;
  const typing = addMsg("सोच रहा हूँ...", "typing");
  try {
    const hist = state.history[state.currentBot] || [];
    const res = await fetch("/chat/" + state.currentBot, {
      method: "POST", headers: headers(),
      body: JSON.stringify({ message: text, history: hist })
    });
    const data = await res.json();
    typing.remove();
    if (!res.ok) addMsg("त्रुटि: " + (data.detail || res.status), "bot error");
    else {
      addMsg(data.reply, "bot");
      hist.push({ role: "user", content: text });
      hist.push({ role: "assistant", content: data.reply });
      state.history[state.currentBot] = hist;
    }
  } catch (e) {
    typing.remove(); addMsg("नेटवर्क त्रुटि: " + e.message, "bot error");
  } finally { sendBtn.disabled = false; msgInput.focus(); }
}
sendBtn.addEventListener("click", sendMessage);
msgInput.addEventListener("keydown", e => { if (e.key === "Enter") sendMessage(); });

$("btnNewBot").addEventListener("click", () => {
  $("nb_id").value = ""; $("nb_name").value = ""; $("nb_domain").value = "";
  $("nb_prompt").value = ""; $("nb_api_key").value = ""; $("nb_provider_choice").value = "1";
  applyPreset(); openModal("newBotModal");
});
function applyPreset() {
  const p = PRESETS[$("nb_provider_choice").value]; if (!p) return;
  $("nb_base_url").value = p.url; $("nb_env").value = p.env; $("nb_model").value = p.model;
}
$("nb_provider_choice").addEventListener("change", applyPreset);

$("btnAutoPrompt").addEventListener("click", async () => {
  const btn = $("btnAutoPrompt");
  const name = $("nb_name").value.trim() || "AI Assistant";
  const domain = $("nb_domain").value.trim() || "General";
  const lang = $("nb_lang").value;
  btn.disabled = true; btn.textContent = "✨ बन रहा है...";
  try {
    const helper = state.bots.find(b => b.id === "bot_architect") || state.bots[0];
    if (!helper) throw new Error("No helper bot available");
    const question = `एक नया System Prompt बनाओ: नाम=${name}, क्षेत्र=${domain}, भाषा=${lang}. सिर्फ़ System Prompt दो।`;
    const res = await fetch("/chat/" + helper.id, {
      method: "POST", headers: headers(),
      body: JSON.stringify({ message: question, history: [] })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Prompt generation failed");
    $("nb_prompt").value = data.reply; toast("System Prompt तैयार!");
  } catch (e) { toast("Prompt नहीं बना: " + e.message); }
  finally { btn.disabled = false; btn.textContent = "✨ AI से System Prompt बनवाएँ"; }
});

$("btnCreateBot").addEventListener("click", async () => {
  const btn = $("btnCreateBot");
  const bot_id = $("nb_id").value.trim();
  const name = $("nb_name").value.trim();
  const domain = $("nb_domain").value.trim() || "General";
  const language = $("nb_lang").value;
  const preset = PRESETS[$("nb_provider_choice").value];
  const base_url = $("nb_base_url").value.trim();
  const env = $("nb_env").value.trim();
  const model = $("nb_model").value.trim();
  const apiKey = $("nb_api_key").value.trim();
  const system_prompt = $("nb_prompt").value.trim() ||
    `तुम ${name || bot_id} (${domain}) के ${language} AI एजेंट हो।`;

  if (!bot_id || !name || !base_url || !model) { toast("Bot ID, नाम, Base URL, Model ज़रूरी"); return; }
  if (preset.provider !== "ollama" && !env) { toast("API Key Env Var ज़रूरी"); return; }

  btn.disabled = true; btn.textContent = "बन रहा है...";
  try {
    const res = await fetch("/bots?bot_id=" + encodeURIComponent(bot_id), {
      method: "POST", headers: headers(),
      body: JSON.stringify({ name, domain, language, provider: preset.provider,
        base_url, api_key_env: env, model, system_prompt })
    });
    const data = await res.json();
    if (res.status === 401) {
      if (promptForKey("🔒 API Key ज़रूरी है।")) {
        btn.disabled = false; btn.textContent = "बॉट बनाएँ";
        return $("btnCreateBot").click();
      }
      throw new Error("API Key आवश्यक है");
    }
    if (!res.ok) throw new Error(data.detail || "Create failed");

    if (apiKey) {
      await fetch("/bots/" + encodeURIComponent(bot_id) + "/key", {
        method: "POST", headers: headers(),
        body: JSON.stringify({ api_key: apiKey })
      });
    }
    toast("✅ बॉट तैयार: " + name);
    closeModal("newBotModal");
    state.currentBot = bot_id;
    await loadBots();
  } catch (e) { toast("त्रुटि: " + e.message); }
  finally { btn.disabled = false; btn.textContent = "बॉट बनाएँ"; }
});

$("btnDelete").addEventListener("click", async () => {
  if (!state.currentBot) return;
  if (!confirm(`क्या '${state.currentBot}' डिलीट करें?`)) return;
  try {
    const res = await fetch("/bots/" + encodeURIComponent(state.currentBot), {
      method: "DELETE", headers: headers()
    });
    if (!res.ok) throw new Error((await res.json()).detail || "Delete failed");
    toast("🗑️ डिलीट हो गया");
    state.currentBot = ""; await loadBots();
  } catch (e) { toast("त्रुटि: " + e.message); }
});

$("btnMemory").addEventListener("click", () => {
  if (!state.currentBot) return;
  $("mem_bot_id").textContent = state.currentBot;
  $("mem_texts").value = ""; openModal("memoryModal");
});
$("btnAddMemory").addEventListener("click", async () => {
  const lines = $("mem_texts").value.split("\\n").map(s => s.trim()).filter(Boolean);
  if (!lines.length) { toast("कुछ लिखें"); return; }
  const btn = $("btnAddMemory");
  btn.disabled = true; btn.textContent = "जोड़ रहा हूँ...";
  try {
    const res = await fetch("/memory/" + encodeURIComponent(state.currentBot) + "/add", {
      method: "POST", headers: headers(),
      body: JSON.stringify({ texts: lines })
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Memory add failed");
    toast(`✅ ${data.added} chunks जोड़े गए (कुल ${data.total})`);
    closeModal("memoryModal");
  } catch (e) { toast("त्रुटि: " + e.message); }
  finally { btn.disabled = false; btn.textContent = "Memory में जोड़ें"; }
});

// ---------- EMBED MODAL (Iframe + Floating दोनों) ----------
$("btnEmbed").addEventListener("click", () => {
  if (!state.currentBot) { toast("पहले कोई बॉट चुनें"); return; }
  const link = location.origin + "/c/" + state.currentBot;
  $("embed_link").value = link;
  // Simple iframe
  $("embed_code").value =
    '<iframe src="' + link + '" style="width:100%;height:600px;border:none;border-radius:12px;"></iframe>';
  // Floating widget
  const floating =
    '<!-- Floating Chat Button — </body> से ठीक पहले लगाएँ -->\\n' +
    '<script>\\n' +
    '(function(){\\n' +
    '  var U = "' + link + '";\\n' +
    '  var b = document.createElement("div");\\n' +
    '  b.innerHTML = "💬";\\n' +
    '  b.style.cssText = "position:fixed;bottom:20px;right:20px;width:60px;height:60px;border-radius:50%;background:#4f46e5;color:#fff;font-size:28px;display:flex;align-items:center;justify-content:center;cursor:pointer;box-shadow:0 4px 16px rgba(0,0,0,0.3);z-index:99999;user-select:none;";\\n' +
    '  var x = document.createElement("div");\\n' +
    '  x.style.cssText = "position:fixed;bottom:90px;right:20px;width:380px;height:560px;background:#fff;border-radius:16px;box-shadow:0 10px 40px rgba(0,0,0,0.3);display:none;overflow:hidden;z-index:99999;";\\n' +
    '  x.innerHTML = \\'<div style="display:flex;justify-content:space-between;align-items:center;background:#4f46e5;color:#fff;padding:10px 14px;font-family:sans-serif;"><b>Chat with us</b><span id="cb-close" style="cursor:pointer;font-size:20px;">×</span></div><iframe src="\\'+U+\\'" style="width:100%;height:calc(100% - 44px);border:none;"></iframe>\\';\\n' +
    '  document.body.appendChild(b);\\n' +
    '  document.body.appendChild(x);\\n' +
    '  b.onclick = function(){ x.style.display = x.style.display === "block" ? "none" : "block"; };\\n' +
    '  x.querySelector("#cb-close").onclick = function(){ x.style.display = "none"; };\\n' +
    '})();\\n' +
    '<\\/script>';
  $("embed_code_floating").value = floating;
  openModal("embedModal");
});

$("btnCopyIframe").addEventListener("click", () => {
  navigator.clipboard.writeText($("embed_code").value)
    .then(() => toast("✅ Iframe कोड कॉपी हो गया"))
    .catch(() => toast("कॉपी नहीं हो पाया — मैनुअली कॉपी करें"));
});
$("btnCopyFloating").addEventListener("click", () => {
  navigator.clipboard.writeText($("embed_code_floating").value)
    .then(() => toast("✅ Floating कोड कॉपी हो गया"))
    .catch(() => toast("कॉपी नहीं हो पाया — मैनुअली कॉपी करें"));
});

$("btnLogout").addEventListener("click", () => {
  if (!confirm("API Key भूलकर लॉगआउट करें?")) return;
  localStorage.removeItem("api_key"); API_KEY = "";
  toast("लॉगआउट हो गया"); setTimeout(() => location.reload(), 800);
});

loadBots();
</script>
</body>
</html>
"""

# ============================================================
# PUBLIC CHAT PAGE
# ============================================================
PUBLIC_PAGE = COMMON_HEAD.format(title="Chat") + """
<div class="container">
  <div class="header">
    <h1 id="botTitle">AI Assistant</h1>
  </div>
  <div class="chat-box" id="chatBox"></div>
  <div class="input-area">
    <input id="msgInput" type="text" placeholder="अपना संदेश लिखें..." autocomplete="off"/>
    <button id="sendBtn">भेजें</button>
  </div>
</div>
<div class="toast" id="toast"></div>

<script>
const $ = (id) => document.getElementById(id);
const BOT_ID = location.pathname.split("/").pop();
const chatBox = $("chatBox"), msgInput = $("msgInput"), sendBtn = $("sendBtn");
let history = [];
let botName = "AI Assistant";

function addMsg(text, cls) {
  const div = document.createElement("div");
  div.className = "msg " + cls; div.textContent = text;
  chatBox.appendChild(div); chatBox.scrollTop = chatBox.scrollHeight;
}

async function initBot() {
  try {
    const res = await fetch("/public/bots/" + encodeURIComponent(BOT_ID));
    if (!res.ok) throw new Error("Bot नहीं मिला");
    const data = await res.json();
    botName = data.name || "AI Assistant";
    $("botTitle").textContent = "💬 " + botName;
    document.title = botName;
    addMsg(`नमस्ते! मैं ${botName} हूँ। कैसे मदद कर सकता हूँ?`, "bot");
  } catch (e) {
    addMsg("यह चैटबॉट उपलब्ध नहीं है। " + e.message, "bot error");
  }
}

async function sendMessage() {
  const text = msgInput.value.trim();
  if (!text) return;
  addMsg(text, "user");
  msgInput.value = ""; sendBtn.disabled = true;
  const typing = document.createElement("div");
  typing.className = "msg typing"; typing.textContent = "सोच रहा हूँ...";
  chatBox.appendChild(typing); chatBox.scrollTop = chatBox.scrollHeight;
  try {
    const res = await fetch("/public/chat/" + encodeURIComponent(BOT_ID), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, history: history })
    });
    const data = await res.json();
    typing.remove();
    if (!res.ok) addMsg("त्रुटि: " + (data.detail || res.status), "bot error");
    else {
      addMsg(data.reply, "bot");
      history.push({ role: "user", content: text });
      history.push({ role: "assistant", content: data.reply });
    }
  } catch (e) {
    typing.remove(); addMsg("नेटवर्क त्रुटि: " + e.message, "bot error");
  } finally { sendBtn.disabled = false; msgInput.focus(); }
}
sendBtn.addEventListener("click", sendMessage);
msgInput.addEventListener("keydown", e => { if (e.key === "Enter") sendMessage(); });

initBot();
</script>
</body>
</html>
"""


@router.get("/admin", response_class=HTMLResponse, include_in_schema=False)
def serve_admin():
    return HTMLResponse(content=ADMIN_PAGE)


@router.get("/c/{bot_id}", response_class=HTMLResponse, include_in_schema=False)
def serve_public(bot_id: str):
    return HTMLResponse(content=PUBLIC_PAGE)


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
def serve_root():
    return HTMLResponse(
        content='<html><head><meta http-equiv="refresh" content="0; url=/admin"></head>'
                '<body>Redirecting to /admin...</body></html>'
    )
