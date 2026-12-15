"""Streamlit web UI — bots + chat + vector memory + provider config."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from dotenv import load_dotenv

from src.ai_engine import invoke_ai, get_api_key
from src.config_manager import load_bots, save_bots
from src.bot_factory import PROVIDER_PRESETS
from src.memory.vector_store import get_store
from src.validators import validate_bot_id, validate_url, validate_model, validate_env_var

load_dotenv()

st.set_page_config(page_title="Master AI Workspace", page_icon="🤖", layout="wide")

if "bots" not in st.session_state:
    st.session_state.bots = load_bots()
if "active_bot" not in st.session_state:
    st.session_state.active_bot = None
if "history" not in st.session_state:
    st.session_state.history = {}

st.title("🤖 Master AI Workspace v2.0")

with st.sidebar:
    st.header("Bots")
    bots = st.session_state.bots

    if st.button("🔄 Reload config"):
        st.session_state.bots = load_bots()
        st.rerun()

    if bots:
        choice = st.selectbox(
            "Bot चुनें", options=list(bots.keys()),
            format_func=lambda k: f"{bots[k]['name']} ({k})",
        )
        if st.button("▶ Activate"):
            st.session_state.active_bot = choice
            st.session_state.history.setdefault(choice, [])
            st.rerun()
        if st.button("🧹 Clear chat") and st.session_state.active_bot:
            st.session_state.history[st.session_state.active_bot] = []
            st.rerun()
    else:
        st.info("कोई बॉट नहीं।")

    st.divider()
    st.subheader("नया बॉट")
    with st.form("new_bot_form"):
        bot_id = st.text_input("Bot ID", placeholder="agri_helper")
        name = st.text_input("नाम", placeholder="Agri Helper")
        domain = st.text_input("क्षेत्र", placeholder="Agriculture")
        language = st.selectbox("भाषा", ["Hindi", "English", "Hinglish"])
        p_label = st.selectbox("Provider", options=list(PROVIDER_PRESETS.keys()),
                               format_func=lambda k: PROVIDER_PRESETS[k]["label"])
        preset = PROVIDER_PRESETS[p_label]
        base_url = st.text_input("Base URL", value=preset["default_url"])
        env_var = st.text_input("API Key Env Var", value=preset["default_env"])
        model = st.text_input("Model", value=preset["default_model"])
        system_prompt = st.text_area("System Prompt",
                                     value="तुम एक स्पष्ट और सटीक AI सहायक हो।")
        submitted = st.form_submit_button("Create")

    if submitted:
        err = validate_bot_id(bot_id) or validate_url(base_url) or validate_model(model)
        if preset["provider"] != "ollama":
            err = err or validate_env_var(env_var)
        if err:
            st.error(err)
        elif bot_id in bots:
            st.error("Bot ID पहले से मौजूद है।")
        else:
            bots[bot_id] = {
                "name": name or bot_id, "domain": domain or "General",
                "language": language, "provider": preset["provider"],
                "base_url": base_url,
                "api_key_env": env_var if preset["provider"] != "ollama" else "",
                "model": model, "system_prompt": system_prompt,
            }
            save_bots(bots)
            st.success(f"✅ '{bot_id}' बन गया।")
            st.rerun()

# ---- Chat ----
active = st.session_state.active_bot
if not active or active not in st.session_state.bots:
    st.info("👉 Sidebar से कोई बॉट activate करें या नया बनाएँ।")
else:
    cfg = st.session_state.bots[active]
    st.subheader(f"{cfg['name']} — {cfg['domain']}  ({cfg['model']})")

    if (cfg.get("provider") or "").lower() != "ollama" and not get_api_key(cfg.get("api_key_env", "")):
        st.warning(f"⚠️ '{cfg.get('api_key_env')}' env var सेट नहीं है।")

    # Vector memory panel
    with st.expander("🧠 Vector Memory (RAG)"):
        try:
            store = get_store()
            st.caption(f"Indexed chunks: {store.stats(active)}")
            with st.form(f"mem_form_{active}"):
                texts = st.text_area("Add knowledge (one item per line)")
                submitted_mem = st.form_submit_button("Add to memory")
            if submitted_mem and texts.strip():
                items = [t.strip() for t in texts.splitlines() if t.strip()]
                n = store.add(active, items)
                st.success(f"✅ {n} items added.")
                st.rerun()
            if st.button("🗑️ Clear memory"):
                store.clear(active)
                st.success("Memory cleared.")
                st.rerun()
        except Exception as exc:
            st.error(f"Vector store unavailable: {exc}")

    history = st.session_state.history.setdefault(active, [])
    for turn in history:
        with st.chat_message(turn["role"]):
            st.markdown(turn["content"])

    if prompt := st.chat_input("अपना संदेश लिखें..."):
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("सोच रहा हूँ..."):
                reply = invoke_ai(cfg, prompt, history=history, bot_id=active)
            st.markdown(reply)
        history.append({"role": "user", "content": prompt})
        history.append({"role": "assistant", "content": reply})
