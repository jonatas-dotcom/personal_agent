from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from config import get_settings


def log_action(action: str, **details: Any) -> None:
    path = get_settings().activity_log
    path.parent.mkdir(parents=True, exist_ok=True)
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "action": action,
        "details": details,
    }
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, ensure_ascii=False, default=str) + "\n")
