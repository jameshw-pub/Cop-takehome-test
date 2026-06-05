from __future__ import annotations

import os
from pathlib import Path


def load_env_file(path: str | Path = ".env") -> None:
    env_path = Path(path)
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


class Settings:
    def __init__(self) -> None:
        self.api_key = os.environ.get("OPENWEATHER_API_KEY", "").strip()
        self.host = os.environ.get("HOST", "127.0.0.1").strip()
        self.port = int(os.environ.get("PORT", "8000"))
        self.default_units = os.environ.get("DEFAULT_UNITS", "imperial").strip()

