from src.validators import validate_bot_id, validate_url, validate_model, validate_env_var


def test_bot_id_ok():
    assert validate_bot_id("my_bot_1") is None
    assert validate_bot_id("Bot") is None


def test_bot_id_bad():
    assert validate_bot_id("") is not None
    assert validate_bot_id("1bot") is not None
    assert validate_bot_id("ab") is not None
    assert validate_bot_id("bad-id") is not None


def test_url():
    assert validate_url("https://api.openai.com/v1") is None
    assert validate_url("http://localhost:8000") is None
    assert validate_url("ftp://x") is not None
    assert validate_url("") is not None


def test_env():
    assert validate_env_var("OPENROUTER_API_KEY") is None
    assert validate_env_var("lowercase") is not None
    assert validate_env_var("") is not None


def test_model():
    assert validate_model("gpt-4") is None
    assert validate_model("") is not None
