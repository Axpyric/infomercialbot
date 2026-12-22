from __future__ import annotations

import ast
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ValidationResult:
    passed: bool
    missing_files: list[str] = field(default_factory=list)
    # Kept for API compatibility; values now describe static source checks only.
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
        "config",
        "config.settings",
        "autonomous_builder",
        "autonomous_builder.core.redaction",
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
        missing = []
        for relative_path in self.REQUIRED_FILES:
            path = root / relative_path
            try:
                path.resolve(strict=True).relative_to(root)
            except (OSError, RuntimeError, ValueError):
                missing.append(relative_path)
                continue
            if not path.is_file():
                missing.append(relative_path)
        import_errors = self._validate_import_sources(root)
        return ValidationResult(passed=(len(missing) == 0 and len(import_errors) == 0), missing_files=missing, import_errors=import_errors)

    def _validate_import_sources(self, root: Path) -> dict[str, str]:
        errors: dict[str, str] = {}
        for module_name in self.REQUIRED_IMPORTS:
            module_path = root.joinpath(*module_name.split("."))
            candidates = (module_path.with_suffix(".py"), module_path / "__init__.py")
            source_path = None
            for candidate in candidates:
                try:
                    candidate.resolve(strict=True).relative_to(root)
                except (OSError, RuntimeError, ValueError):
                    continue
                if candidate.is_file():
                    source_path = candidate
                    break
            if source_path is None:
                errors[module_name] = f"Module source not found under target workspace: {module_path}"
                continue
            try:
                ast.parse(source_path.read_text(encoding="utf-8"), filename=str(source_path))
            except (OSError, UnicodeError, SyntaxError) as exc:
                errors[module_name] = f"{type(exc).__name__}: {exc}"
        return errors
