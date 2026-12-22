from __future__ import annotations

import importlib
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ValidationResult:
    passed: bool
    missing_files: list[str] = field(default_factory=list)
    import_errors: dict[str, str] = field(default_factory=dict)


class BuildValidator:
    REQUIRED_FILES = (
        "README.md",
        "pyproject.toml",
        "config/settings.py",
        "autonomous_builder/__init__.py",
        "autonomous_builder/cli.py",
        "autonomous_builder/core/bootstrap.py",
        "autonomous_builder/core/orchestrator.py",
        "autonomous_builder/core/planner.py",
        "autonomous_builder/execution/executor.py",
        "autonomous_builder/verification/test_runner.py",
        "autonomous_builder/packaging/archive_builder.py",
    )
    REQUIRED_IMPORTS = (
        "autonomous_builder",
        "autonomous_builder.cli",
        "autonomous_builder.core.bootstrap",
        "autonomous_builder.core.orchestrator",
        "autonomous_builder.core.planner",
        "autonomous_builder.execution.executor",
        "autonomous_builder.verification.test_runner",
        "autonomous_builder.packaging.archive_builder",
    )

    def validate(self, repo_root: Path) -> ValidationResult:
        root = repo_root.resolve()
        missing = [rel for rel in self.REQUIRED_FILES if not (root / rel).exists()]
        import_errors: dict[str, str] = {}
        for mod in self.REQUIRED_IMPORTS:
            try:
                importlib.import_module(mod)
            except Exception as exc:
                import_errors[mod] = str(exc)
        return ValidationResult(passed=(len(missing) == 0 and len(import_errors) == 0), missing_files=missing, import_errors=import_errors)
