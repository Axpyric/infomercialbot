from __future__ import annotations

import ast
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from autonomous_builder.core.redaction import redact_sensitive_values
from autonomous_builder.execution.workspace import WorkspaceManager


@dataclass
class ChangeRecord:
    relative_path: str
    action: str
    timestamp: str
    existed_before: bool
    previous_content: str | None = None


class CodeGenerator:
    def __init__(self, workspace: WorkspaceManager, audit_log: Path | None = None) -> None:
        self.workspace = workspace
        self.audit_log = audit_log.resolve() if audit_log else None
        self.changes: list[ChangeRecord] = []

    def validate_syntax(self, source: str, filename: str = "<generated>") -> tuple[bool, str | None]:
        try:
            ast.parse(source, filename=filename)
            return True, None
        except SyntaxError as exc:
            return False, f"{exc.msg} (line {exc.lineno})"

    def write_python_file(self, relative_path: str, content: str, overwrite: bool = False) -> ChangeRecord:
        ok, err = self.validate_syntax(content, filename=relative_path)
        if not ok:
            raise ValueError(f"Refusing to write invalid Python syntax to {relative_path}: {err}")

        target = self.workspace.resolve_path(relative_path)
        existed = target.exists()
        if existed and not overwrite:
            raise FileExistsError(f"Refusing to overwrite existing file without explicit approval: {relative_path}")

        prev_content = target.read_text(encoding="utf-8") if existed else None
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

        record = ChangeRecord(
            relative_path=relative_path,
            action="overwrite" if existed else "create",
            timestamp=datetime.now(timezone.utc).isoformat(),
            existed_before=existed,
            previous_content=prev_content,
        )
        self.changes.append(record)
        self._append_audit(record)
        return record

    def rollback_last(self) -> bool:
        if not self.changes:
            return False
        record = self.changes.pop()
        target = self.workspace.resolve_path(record.relative_path)
        if record.existed_before and record.previous_content is not None:
            target.write_text(record.previous_content, encoding="utf-8")
        elif target.exists():
            target.unlink()
        return True

    def _append_audit(self, record: ChangeRecord) -> None:
        if self.audit_log is None:
            return
        self.audit_log.parent.mkdir(parents=True, exist_ok=True)
        entry = redact_sensitive_values({
            "relative_path": record.relative_path,
            "action": record.action,
            "timestamp": record.timestamp,
            "existed_before": record.existed_before,
        })
        with self.audit_log.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")
