from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from autonomous_builder.core.redaction import redact_sensitive_values


class ReportGenerator:
    def generate(
        self,
        output_path: Path,
        objective: str,
        validation: dict[str, Any],
        test_result: dict[str, Any],
        archive: dict[str, Any] | None = None,
    ) -> Path:
        out = output_path.resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        payload = redact_sensitive_values({
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "objective": objective,
            "passed": bool(validation.get("passed", False) and test_result.get("passed", False)),
            "validation": validation,
            "tests": test_result,
            "archive": archive,
        })
        out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return out
