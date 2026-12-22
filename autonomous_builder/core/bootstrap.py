from __future__ import annotations

import sys
from dataclasses import dataclass, field

from autonomous_builder.execution.workspace import WorkspaceBoundaryError
from config.settings import BuilderSettings


@dataclass
class BootstrapResult:
    ok: bool
    python_version: str
    directories_created: list[str] = field(default_factory=list)
    missing_dependencies: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class BootstrapEngine:
    REQUIRED_DIRS = ("artifacts", "logs", "tests", "docs", "config")

    def __init__(self, settings: BuilderSettings) -> None:
        self.settings = settings

    def run(self) -> BootstrapResult:
        py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        warnings: list[str] = []
        if sys.version_info < (3, 11):
            warnings.append(f"Running on Python {py_ver}; Python >=3.11 is recommended.")

        created: list[str] = []
        root = self.settings.workspace_root.resolve()
        for rel in self.REQUIRED_DIRS:
            target = root / rel
            try:
                resolved_target = target.resolve()
            except (OSError, RuntimeError) as exc:
                raise WorkspaceBoundaryError(f"Could not resolve bootstrap path: {rel}") from exc
            if resolved_target != root and root not in resolved_target.parents:
                raise WorkspaceBoundaryError(f"Bootstrap path escapes workspace: {rel}")
            target = resolved_target
            if not target.exists():
                target.mkdir(parents=True, exist_ok=True)
                created.append(rel)

        for target in (self.settings.artifacts_dir, self.settings.logs_dir):
            if not target.exists():
                target.mkdir(parents=True, exist_ok=True)
                rel = str(target)
                if rel not in created:
                    created.append(rel)

        return BootstrapResult(
            ok=True,
            python_version=py_ver,
            directories_created=created,
            missing_dependencies=[],
            warnings=warnings,
        )
