from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path


class CommandNotAllowedError(PermissionError):
    pass


@dataclass
class CommandResult:
    argv: list[str]
    returncode: int
    stdout: str
    stderr: str

    @property
    def ok(self) -> bool:
        return self.returncode == 0


class CommandRunner:
    def __init__(self, allowed_executables: tuple[str, ...] = ("python", "python3", "pytest", "git")) -> None:
        self.allowed_executables = set(allowed_executables)

    def run(self, argv: list[str], cwd: Path, timeout: int = 120) -> CommandResult:
        if not argv:
            raise ValueError("Command argument list must not be empty.")
        exe = Path(argv[0]).name
        if exe not in self.allowed_executables:
            raise CommandNotAllowedError(f"Executable not in allowlist: {argv[0]}")
        completed = subprocess.run(
            argv,
            cwd=str(cwd.resolve()),
            shell=False,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        return CommandResult(list(argv), completed.returncode, completed.stdout, completed.stderr)
