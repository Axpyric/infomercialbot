from pathlib import Path
import pytest

from autonomous_builder.execution.command_runner import CommandNotAllowedError, CommandRunner
from autonomous_builder.execution.executor import ExecutionEngine
from autonomous_builder.execution.permissions import PermissionPolicy
from autonomous_builder.execution.workspace import WorkspaceManager


def test_command_allowlist_and_execution(tmp_path: Path) -> None:
    runner = CommandRunner(("python3",))
    assert Path(runner.allowed_executables["python3"]).is_absolute()
    engine = ExecutionEngine(WorkspaceManager(tmp_path), PermissionPolicy(), runner)
    res = engine.execute_command(["python3", "-c", "print('ok')"])
    assert res.ok is True
    assert "ok" in res.stdout

    with pytest.raises(CommandNotAllowedError):
        engine.execute_command(["rm", "-rf", "."])


def test_path_qualified_allowed_executable_is_rejected(tmp_path: Path) -> None:
    fake_executable = tmp_path / "python3"
    fake_executable.write_text("#!/bin/sh\nexit 99\n", encoding="utf-8")
    fake_executable.chmod(0o755)
    runner = CommandRunner(("python3",))

    with pytest.raises(CommandNotAllowedError):
        runner.run([str(fake_executable), "-c", "pass"], cwd=tmp_path)


def test_audit_log_does_not_store_command_arguments(tmp_path: Path) -> None:
    audit_log = tmp_path / "logs" / "audit.jsonl"
    engine = ExecutionEngine(
        WorkspaceManager(tmp_path),
        PermissionPolicy(),
        CommandRunner(("python3",)),
        audit_log,
    )

    engine.execute_command(["python3", "-c", "pass", "--token", "sensitive-value"])

    entry = audit_log.read_text(encoding="utf-8")
    assert "sensitive-value" not in entry
    assert '"argv"' not in entry
