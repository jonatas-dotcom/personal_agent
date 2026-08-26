from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def _resolve_path(value: str) -> Path:
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = BASE_DIR / path
    return path.resolve()


def _paths_from_env(name: str, default: str) -> tuple[Path, ...]:
    raw = os.getenv(name, default)
    paths = tuple(_resolve_path(item.strip()) for item in raw.split(os.pathsep) if item.strip())
    return paths or (_resolve_path(default),)


def _env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


@dataclass(frozen=True)
class Settings:
    model: str
    session_id: str
    session_db: Path
    read_roots: tuple[Path, ...]
    write_roots: tuple[Path, ...]
    browser_profile: Path
    browser_headless: bool
    activity_log: Path
    google_credentials_path: Path
    google_token_path: Path


def get_settings() -> Settings:
    return Settings(
        model=os.getenv("OPENAI_MODEL", "gpt-5-mini"),
        session_id=os.getenv("AGENT_SESSION_ID", "personal_assistant"),
        session_db=_resolve_path("./data/conversations.db"),
        read_roots=_paths_from_env("AGENT_READ_ROOTS", "./workspace"),
        write_roots=_paths_from_env("AGENT_WRITE_ROOTS", "./workspace"),
        browser_profile=_resolve_path(os.getenv("AGENT_BROWSER_PROFILE", "./browser_profile")),
        browser_headless=_env_bool("AGENT_BROWSER_HEADLESS", False),
        activity_log=_resolve_path("./logs/activity.jsonl"),
        google_credentials_path=_resolve_path(os.getenv("GOOGLE_CREDENTIALS_PATH", "./google_credentials.json")),
        google_token_path=_resolve_path(os.getenv("GOOGLE_TOKEN_PATH", "./data/google_token.json")),
    )
