from pathlib import Path
import pytest

from autonomous_builder.execution.command_runner import CommandNotAllowedError, CommandRunner
from autonomous_builder.execution.executor import ExecutionEngine
from autonomous_builder.execution.permissions import PermissionPolicy
from autonomous_builder.execution.workspace import WorkspaceManager


def test_command_allowlist_and_execution(tmp_path: Path) -> None:
    engine = ExecutionEngine(WorkspaceManager(tmp_path), PermissionPolicy(), CommandRunner(("python3",)))
    res = engine.execute_command(["python3", "-c", "print('ok')"])
    assert res.ok is True
    assert "ok" in res.stdout

    with pytest.raises(CommandNotAllowedError):
        engine.execute_command(["rm", "-rf", "."])
