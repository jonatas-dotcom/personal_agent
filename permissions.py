from __future__ import annotations

from pathlib import Path

from config import BASE_DIR, get_settings


def _is_within(path: Path, roots: tuple[Path, ...]) -> bool:
    for root in roots:
        try:
            path.relative_to(root)
            return True
        except ValueError:
            continue
    return False


def resolve_user_path(value: str, *, write: bool = False) -> Path:
    """Resolve a user supplied path and enforce configured read/write roots."""
    settings = get_settings()
    roots = settings.write_roots if write else settings.read_roots

    path = Path(value).expanduser()
    if not path.is_absolute():
        # Relative paths intentionally point to the agent workspace.
        path = roots[0] / path
    path = path.resolve()

    if not _is_within(path, roots):
        mode = "write" if write else "read"
        allowed = ", ".join(str(root) for root in roots)
        raise PermissionError(f"Path not allowed for {mode}: {path}. Allowed roots: {allowed}")
    return path


def ensure_runtime_dirs() -> None:
    settings = get_settings()
    for path in [
        settings.session_db.parent,
        settings.activity_log.parent,
        settings.browser_profile,
        *settings.read_roots,
        *settings.write_roots,
    ]:
        path.mkdir(parents=True, exist_ok=True)
