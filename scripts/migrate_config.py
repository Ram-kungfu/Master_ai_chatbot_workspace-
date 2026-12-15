"""Migrate config v1 → v2 (wrapper shape) if needed."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config_manager import CONFIG_FILE, CONFIG_VERSION, _migrate


def main() -> None:
    if not os.path.exists(CONFIG_FILE):
        print("Config नहीं मिली।"); return
    raw = json.loads(Path(CONFIG_FILE).read_text(encoding="utf-8"))
    migrated = _migrate(raw)
    Path(CONFIG_FILE).write_text(json.dumps(migrated, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ Migrated to version {CONFIG_VERSION}.")


if __name__ == "__main__":
    main()
