from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from autonomous_builder.core.redaction import redact_sensitive_values


class StateManager:
    def __init__(self, state_file: Path) -> None:
        self.state_file = state_file.resolve()

    def load(self) -> dict[str, Any]:
        if not self.state_file.exists():
            return {"updated_at": None, "plan": None, "last_report": None, "last_archive": None}
        return json.loads(self.state_file.read_text(encoding="utf-8"))

    def save(self, data: dict[str, Any]) -> None:
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        payload = redact_sensitive_values(dict(data))
        payload["updated_at"] = datetime.now(timezone.utc).isoformat()
        self.state_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def update(self, **kwargs: Any) -> dict[str, Any]:
        current = self.load()
        current.update(kwargs)
        self.save(current)
        return current
