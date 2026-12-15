"""Bot creation wizard."""
from typing import Dict
from .ai_engine import invoke_ai
from .config_manager import save_bots, validate_bot_cfg
from .logger import get_logger
from .validators import validate_bot_id, validate_url, validate_model, validate_env_var

log = get_logger(__name__)

PROVIDER_PRESETS = {
    "1": {"provider": "openai_compatible", "label": "OpenRouter",
          "default_url": "https://openrouter.ai/api/v1/chat/completions",
          "default_env": "OPENROUTER_API_KEY", "default_model": "google/gemini-2.0-flash-001"},
    "2": {"provider": "gemini", "label": "Google Gemini",
          "default_url": "https://generativelanguage.googleapis.com/v1beta",
          "default_env": "GEMINI_API_KEY", "default_model": "gemini-2.5-flash"},
    "3": {"provider": "openai_compatible", "label": "OpenAI",
          "default_url": "https://api.openai.com/v1/chat/completions",
          "default_env": "OPENAI_API_KEY", "default_model": "gpt-4o-mini"},
    "4": {"provider": "anthropic", "label": "Anthropic Claude",
          "default_url": "https://api.anthropic.com/v1/messages",
          "default_env": "ANTHROPIC_API_KEY", "default_model": "claude-3-5-sonnet-latest"},
    "5": {"provider": "openai_compatible", "label": "Groq",
          "default_url": "https://api.groq.com/openai/v1/chat/completions",
          "default_env": "GROQ_API_KEY", "default_model": "llama-3.3-70b-versatile"},
    "6": {"provider": "ollama", "label": "Ollama (local)",
          "default_url": "http://localhost:11434",
          "default_env": "", "default_model": "llama3.2"},
}


def _p(prompt: str, default: str = "") -> str:
    s = f" [{default}]" if default else ""
    return input(f"{prompt}{s}: ").strip() or default


def create_bot_workspace(bots: Dict) -> None:
    print("\n================ CREATE NEW BOT ================")
    while True:
        bot_id = _p("1. Bot ID (letters/digits/underscore, 3–50)")
        err = validate_bot_id(bot_id)
        if err:
            print(f"❌ {err}"); continue
        if bot_id in bots and _p(f"'{bot_id}' exists. Overwrite? (y/n)", "n").lower() != "y":
            return
        break

    name = _p("2. नाम") or bot_id
    domain = _p("3. क्षेत्र") or "General"
    goal = _p("4. उद्देश्य") or "यूज़र की मदद"
    language = _p("5. भाषा", "Hindi")

    print("\n6. AI Provider:")
    for k, v in PROVIDER_PRESETS.items():
        print(f"   {k}) {v['label']}")
    preset = PROVIDER_PRESETS.get(_p("विकल्प", "1")) or PROVIDER_PRESETS["1"]

    while True:
        base_url = _p("   Base URL", preset["default_url"])
        err = validate_url(base_url)
        if not err: break
        print(f"❌ {err}")

    env_var = ""
    if preset["provider"] != "ollama":
        while True:
            env_var = _p("   API Key Env Var", preset["default_env"])
            err = validate_env_var(env_var)
            if not err: break
            print(f"❌ {err}")

    while True:
        model = _p("   Model", preset["default_model"])
        err = validate_model(model)
        if not err: break
        print(f"❌ {err}")

    print("\n7. System Prompt: a) AI auto-gen, b) manual")
    mode = _p("विकल्प", "a").lower()
    temp_cfg = {
        "provider": preset["provider"], "base_url": base_url,
        "api_key_env": env_var, "model": model,
        "system_prompt": "तुम स्पष्ट और सटीक AI सहायक हो।",
    }
    if mode == "a":
        architect_prompt = (
            f"नया AI Chatbot System Prompt बनाओ:\nनाम: {name}\nक्षेत्र: {domain}\n"
            f"उद्देश्य: {goal}\nभाषा: {language}\nसिर्फ़ System Prompt दो।"
        )
        print("System Prompt तैयार हो रहा है...")
        generated = invoke_ai(temp_cfg, architect_prompt)
        if generated.startswith("["):
            print(f"⚠️ {generated}")
            system_prompt = _p("मैन्युअल Prompt",
                               f"तुम {name} ({domain}) के {language} AI एजेंट हो।")
        else:
            print("\n--- Generated ---\n" + generated)
            system_prompt = generated if _p("रखें? (y/n)", "y").lower() == "y" \
                else (_p("अपना Prompt") or generated)
    else:
        system_prompt = _p("System Prompt") or \
            f"तुम {name} ({domain}) के {language} AI एजेंट हो।"

    cfg = {
        "name": name, "domain": domain, "language": language,
        "provider": preset["provider"], "base_url": base_url,
        "api_key_env": env_var, "model": model,
        "system_prompt": system_prompt,
    }
    err = validate_bot_cfg(cfg)
    if err:
        print(f"❌ {err}"); return
    bots[bot_id] = cfg
    save_bots(bots)
    print(f"\n✅ '{name}' (ID: {bot_id}) सेव हो गया।")
