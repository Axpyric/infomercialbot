from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from autonomous_builder.core.redaction import redact_sensitive_values
from autonomous_builder.execution.command_runner import CommandResult, CommandRunner
from autonomous_builder.execution.permissions import PermissionPolicy
from autonomous_builder.execution.workspace import WorkspaceManager


class ExecutionEngine:
    def __init__(
        self,
        workspace: WorkspaceManager,
        policy: PermissionPolicy,
        runner: CommandRunner | None = None,
        audit_log: Path | None = None,
    ) -> None:
        self.workspace = workspace
        self.policy = policy
        self.runner = runner or CommandRunner()
        self.audit_log = audit_log.resolve() if audit_log else None

    def execute_command(self, argv: list[str], relative_cwd: str = ".", operation_kind: str = "local_command") -> CommandResult:
        if operation_kind in {"network", "git_push", "destructive"}:
            self.policy.check(operation_kind)
        cwd = self.workspace.resolve_path(relative_cwd)
        result = self.runner.run(argv, cwd=cwd)
        if self.audit_log is not None:
            self.audit_log.parent.mkdir(parents=True, exist_ok=True)
            entry = redact_sensitive_values({
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "operation": operation_kind,
                "executable": Path(result.argv[0]).name,
                "argument_count": len(result.argv) - 1,
                "returncode": result.returncode,
            })
            with self.audit_log.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry) + "\n")
        return result
