from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

IGNORED_DIRS = {".git", "__pycache__", ".pytest_cache", "venv", ".venv", "node_modules", ".eggs"}


@dataclass
class RepositoryInventory:
    root: str
    files: list[str] = field(default_factory=list)
    directories: list[str] = field(default_factory=list)
    config_files: list[str] = field(default_factory=list)
    test_files: list[str] = field(default_factory=list)
    file_count: int = 0


class RepositoryAnalyzer:
    CONFIG_NAMES = {"pyproject.toml", "setup.py", "setup.cfg", "requirements.txt", ".env.example"}

    def inspect(self, target_dir: Path) -> RepositoryInventory:
        root = target_dir.resolve()
        if not root.exists():
            raise FileNotFoundError(f"Target repository does not exist: {root}")
        if not root.is_dir():
            raise NotADirectoryError(f"Target repository is not a directory: {root}")

        files: list[str] = []
        dirs: list[str] = []
        configs: list[str] = []
        tests: list[str] = []

        for path in sorted(root.rglob("*")):
            relative_path = path.relative_to(root)
            if path.is_symlink():
                continue
            if any(part in IGNORED_DIRS or part.endswith(".egg-info") for part in relative_path.parts):
                continue
            rel = str(relative_path)
            if path.is_dir():
                dirs.append(rel)
            elif path.is_file():
                files.append(rel)
                if path.name in self.CONFIG_NAMES:
                    configs.append(rel)
                if path.name.startswith("test_") and path.suffix == ".py":
                    tests.append(rel)

        return RepositoryInventory(
            root=str(root),
            files=files,
            directories=dirs,
            config_files=configs,
            test_files=tests,
            file_count=len(files),
        )
