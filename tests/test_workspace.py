from pathlib import Path
import pytest

from autonomous_builder.execution.workspace import WorkspaceBoundaryError, WorkspaceManager


def test_workspace_boundary_enforced(tmp_path: Path) -> None:
    wm = WorkspaceManager(tmp_path)
    inside = wm.resolve_path("src/app.py")
    assert inside.parent == tmp_path.resolve() / "src"
    with pytest.raises(WorkspaceBoundaryError):
        wm.resolve_path("../outside.txt")
