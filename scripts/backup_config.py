"""Manually backup current bots_config.json."""
import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config_manager import CONFIG_FILE, BACKUP_DIR


def main() -> None:
    if not os.path.exists(CONFIG_FILE):
        print("Config file नहीं मिली।")
        sys.exit(1)
    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    dst = Path(BACKUP_DIR) / f"bots_config_{ts}.json"
    dst.write_text(Path(CONFIG_FILE).read_text(encoding="utf-8"), encoding="utf-8")
    print(f"✅ Backup: {dst}")


if __name__ == "__main__":
    main()
