from src.ai_engine import invoke_ai


def test_missing_key_returns_error(monkeypatch):
    monkeypatch.delenv("MISSING_KEY", raising=False)
    cfg = {
        "provider": "openai_compatible",
        "base_url": "https://example.com/v1/chat/completions",
        "api_key_env": "MISSING_KEY",
        "model": "test",
        "system_prompt": "hi",
    }
    reply = invoke_ai(cfg, "hello", use_rag=False)
    assert reply.startswith("[त्रुटि")


def test_unknown_provider(monkeypatch):
    monkeypatch.setenv("TEST_KEY", "abc")
    cfg = {
        "provider": "unknown_xyz",
        "base_url": "https://example.com/v1/chat/completions",
        "api_key_env": "TEST_KEY",
        "model": "test",
        "system_prompt": "hi",
    }
    reply = invoke_ai(cfg, "hello", use_rag=False)
    assert "अज्ञात provider" in reply
