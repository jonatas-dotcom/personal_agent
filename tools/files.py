from __future__ import annotations

import shutil
from pathlib import Path

from agents.decorators import tool

from activity_log import log_action
from permissions import resolve_user_path


@tool
def list_files(path: str = ".", max_items: int = 100) -> str:
    """List files and directories inside an allowed local folder."""
    target = resolve_user_path(path)
    if not target.exists():
        return f"Path does not exist: {target}"
    if not target.is_dir():
        return f"Not a directory: {target}"

    items = sorted(target.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))[:max_items]
    lines = []
    for item in items:
        kind = "DIR" if item.is_dir() else "FILE"
        size = "" if item.is_dir() else f" ({item.stat().st_size} bytes)"
        lines.append(f"{kind}\t{item.name}{size}")
    log_action("list_files", path=str(target), count=len(items))
    return "\n".join(lines) if lines else "Directory is empty."


@tool
def read_text_file(path: str, max_chars: int = 20000) -> str:
    """Read a UTF-8 text-like local file from an allowed read root."""
    target = resolve_user_path(path)
    if not target.exists() or not target.is_file():
        return f"File does not exist: {target}"
    data = target.read_text(encoding="utf-8", errors="replace")
    log_action("read_text_file", path=str(target), chars=min(len(data), max_chars))
    if len(data) > max_chars:
        return data[:max_chars] + f"\n\n[TRUNCATED: {len(data) - max_chars} chars omitted]"
    return data


@tool(needs_approval=True)
def write_text_file(path: str, content: str, overwrite: bool = False) -> str:
    """Create or overwrite a text file in an allowed write root. Requires approval."""
    target = resolve_user_path(path, write=True)
    if target.exists() and not overwrite:
        return f"Refusing to overwrite existing file without overwrite=true: {target}"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    log_action("write_text_file", path=str(target), chars=len(content), overwrite=overwrite)
    return f"Saved: {target}"


@tool(needs_approval=True)
def move_file(source: str, destination: str) -> str:
    """Move a local file inside allowed roots. Requires approval."""
    src = resolve_user_path(source)
    dst = resolve_user_path(destination, write=True)
    if not src.exists() or not src.is_file():
        return f"Source file does not exist: {src}"
    if dst.exists():
        return f"Destination already exists: {dst}"
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dst))
    log_action("move_file", source=str(src), destination=str(dst))
    return f"Moved {src.name} -> {dst}"
