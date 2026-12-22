from pathlib import Path

from autonomous_builder.core.bootstrap import BootstrapEngine
from config.settings import BuilderSettings


def test_bootstrap_creates_directories(tmp_path: Path) -> None:
    settings = BuilderSettings.from_env(tmp_path)
    res = BootstrapEngine(settings).run()
    assert res.ok is True
    assert (tmp_path / "artifacts").is_dir()
    assert (tmp_path / "logs").is_dir()
