import os
import pytest
from src import config_manager


def test_load_creates_default(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(config_manager, "CONFIG_FILE", "bots_config.json")
    monkeypatch.setattr(config_manager, "BACKUP_DIR", "data/backups")
    bots = config_manager.load_bots()
    assert "bot_architect" in bots
    assert os.path.exists("bots_config.json")


def test_save_and_load_roundtrip(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(config_manager, "CONFIG_FILE", "bots_config.json")
    monkeypatch.setattr(config_manager, "BACKUP_DIR", "data/backups")
    sample = {
        "test_bot": {
            "name": "Test", "domain": "T", "language": "EN",
            "provider": "openai_compatible",
            "base_url": "https://example.com/v1/chat/completions",
            "api_key_env": "TEST_KEY", "model": "gpt-test",
            "system_prompt": "You are a test bot.",
        }
    }
    config_manager.save_bots(sample)
    loaded = config_manager.load_bots()
    assert loaded == sample


def test_corrupt_file_recovers(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(config_manager, "CONFIG_FILE", "bots_config.json")
    monkeypatch.setattr(config_manager, "BACKUP_DIR", "data/backups")
    with open("bots_config.json", "w") as f:
        f.write("{not valid json")
    bots = config_manager.load_bots()
    assert "bot_architect" in bots
