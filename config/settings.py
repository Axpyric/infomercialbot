from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class BuilderSettings:
    workspace_root: Path
    artifacts_dir: Path
    logs_dir: Path
    max_repair_attempts: int = 2
    allow_network: bool = False
    allow_git_push: bool = False
    allow_destructive: bool = False
    allowed_commands: tuple[str, ...] = field(
        default_factory=lambda: ("python", "python3", "pytest", "git")
    )

    @classmethod
    def from_env(cls, workspace: Path | None = None) -> "BuilderSettings":
        root = (workspace or Path(os.environ.get("AB_WORKSPACE", "."))).resolve()
        artifacts = Path(os.environ.get("AB_ARTIFACTS_DIR", root / "artifacts"))
        if not artifacts.is_absolute():
            artifacts = (root / artifacts).resolve()
        logs = Path(os.environ.get("AB_LOGS_DIR", root / "logs"))
        if not logs.is_absolute():
            logs = (root / logs).resolve()
        max_repairs = int(os.environ.get("AB_MAX_REPAIR_ATTEMPTS", "2"))

        def _flag(name: str, default: bool = False) -> bool:
            val = os.environ.get(name)
            if val is None:
                return default
            return val.strip().lower() in {"1", "true", "yes", "on"}

        return cls(
            workspace_root=root,
            artifacts_dir=artifacts,
            logs_dir=logs,
            max_repair_attempts=max(0, max_repairs),
            allow_network=_flag("AB_ALLOW_NETWORK", False),
            allow_git_push=_flag("AB_ALLOW_GIT_PUSH", False),
            allow_destructive=_flag("AB_ALLOW_DESTRUCTIVE", False),
        )
