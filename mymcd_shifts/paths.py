"""Single source of truth for where runtime files live (repo root)."""
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT_DIR / "config.json"
CREDENTIALS_PATH = ROOT_DIR / "credentials.json"
TOKEN_PATH = ROOT_DIR / "token.json"
EXPORT_DIR = ROOT_DIR / "Exported_shifts"


def load_config():
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"Config file not found at {CONFIG_PATH}. Run setup.py first."
        )
    with CONFIG_PATH.open() as f:
        return json.load(f)


def save_config(config):
    with CONFIG_PATH.open("w") as f:
        json.dump(config, f)
