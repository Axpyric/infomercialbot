from pathlib import Path

import pytest

from autonomous_builder.core.bootstrap import BootstrapEngine
from autonomous_builder.execution.workspace import WorkspaceBoundaryError
from config.settings import BuilderSettings


def test_bootstrap_creates_directories(tmp_path: Path) -> None:
    settings = BuilderSettings.from_env(tmp_path)
    res = BootstrapEngine(settings).run()
    assert res.ok is True
    assert (tmp_path / "artifacts").is_dir()
    assert (tmp_path / "logs").is_dir()


def test_bootstrap_rejects_directory_symlink_outside_workspace(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    outside = tmp_path / "outside"
    (workspace / "tests").symlink_to(outside, target_is_directory=True)

    with pytest.raises(WorkspaceBoundaryError):
        BootstrapEngine(BuilderSettings.from_env(workspace)).run()

    assert not outside.exists()
