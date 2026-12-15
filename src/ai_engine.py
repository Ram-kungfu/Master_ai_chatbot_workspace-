"""Provider router + RAG injection + per-bot API key override."""
import os
from typing import Dict, List, Optional

from .logger import get_logger
from .providers import (
    AIProvider, ProviderError,
    OpenAICompatibleProvider, GeminiProvider,
    AnthropicProvider, OllamaProvider,
)

log = get_logger(__name__)

PROVIDERS = {
    "openai_compatible": OpenAICompatibleProvider,
    "openai": OpenAICompatibleProvider,
    "openrouter": OpenAICompatibleProvider,
    "groq": OpenAICompatibleProvider,
    "together": OpenAICompatibleProvider,
    "deepseek": OpenAICompatibleProvider,
    "gemini": GeminiProvider,
    "anthropic": AnthropicProvider,
    "claude": AnthropicProvider,
    "ollama": OllamaProvider,
}


def get_api_key(env_name: str) -> str:
    """Get API key from environment variable."""
    return os.environ.get(env_name, "").strip() if env_name else ""


def _get_bot_key_override(bot_id: Optional[str]) -> str:
    """
    Check if a per-bot API key was provided from frontend/API.
    Uses fastapi_server.BOT_KEYS if available (safe fallback otherwise).
    """
    if not bot_id:
        return ""
    try:
        from .integrations.fastapi_server import BOT_KEYS
        return BOT_KEYS.get(bot_id, "")
    except Exception:
        # CLI / Telegram / Streamlit environment — no override store available
        return ""


def _make_provider(cfg: Dict, api_key: str) -> AIProvider:
    pname = (cfg.get("provider") or "openai_compatible").strip().lower()
    cls = PROVIDERS.get(pname)
    if cls is None:
        raise ProviderError(
            f"अज्ञात provider '{pname}'। Supported: {', '.join(sorted(PROVIDERS))}"
        )
    return cls(
        base_url=cfg.get("base_url", ""),
        model=cfg.get("model", ""),
        api_key=api_key,
    )


def _augment_with_rag(bot_id: str, user_message: str, system_prompt: str) -> str:
    """If vector memory has entries, prepend retrieved context to system prompt."""
    try:
        from .memory.vector_store import get_store
        store = get_store()
        if store.stats(bot_id) == 0:
            return system_prompt
        snippets = store.search(bot_id, user_message, k=4)
        if not snippets:
            return system_prompt
        ctx = "\n\n".join(f"[{i+1}] {s[:500]}" for i, s in enumerate(snippets))
        return (
            f"{system_prompt}\n\n"
            f"--- RETRIEVED CONTEXT (use if relevant, cite when possible) ---\n{ctx}\n"
            f"--- END CONTEXT ---"
        )
    except Exception as exc:
        log.warning("RAG augmentation skipped: %s", exc)
        return system_prompt


def invoke_ai(
    bot_cfg: Dict,
    user_message: str,
    history: List[Dict[str, str]] | None = None,
    bot_id: str | None = None,
    use_rag: bool = True,
) -> str:
    """Invoke the AI provider configured for this bot."""
    env_name = bot_cfg.get("api_key_env", "")
    provider_name = (bot_cfg.get("provider") or "").lower()

    # 1) First try per-bot key override (from frontend / API)
    api_key = _get_bot_key_override(bot_id)

    # 2) If not provided, fall back to environment variable
    if not api_key:
        api_key = get_api_key(env_name)

    # 3) Ollama doesn't need any key
    if provider_name != "ollama" and not api_key:
        return (
            f"[त्रुटि: '{env_name}' env var सेट नहीं है। "
            f"export {env_name}='your_api_key']"
        )

    try:
        provider = _make_provider(bot_cfg, api_key)
        system_prompt = bot_cfg.get("system_prompt", "")
        if use_rag and bot_id:
            system_prompt = _augment_with_rag(bot_id, user_message, system_prompt)
        messages = list(history or [])
        messages.append({"role": "user", "content": user_message})
        return provider.chat(system_prompt, messages)
    except ProviderError as exc:
        log.error("Provider error: %s", exc)
        return f"[AI त्रुटि: {exc}]"
    except Exception as exc:
        log.exception("Unexpected AI engine failure")
        return f"[अनपेक्षित त्रुटि: {exc}]"
