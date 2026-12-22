from __future__ import annotations

import shutil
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
        self.allowed_executables: dict[str, str] = {}
        for executable in allowed_executables:
            if not executable or Path(executable).name != executable:
                raise ValueError(f"Allowed executable must be a name, not a path: {executable}")
            resolved = shutil.which(executable)
            if resolved is not None:
                self.allowed_executables[executable] = str(Path(resolved).resolve())

    def run(self, argv: list[str], cwd: Path, timeout: int = 120) -> CommandResult:
        if not argv:
            raise ValueError("Command argument list must not be empty.")
        executable = self.allowed_executables.get(argv[0])
        if executable is None:
            raise CommandNotAllowedError(f"Executable not in allowlist: {argv[0]}")
        completed = subprocess.run(
            [executable, *argv[1:]],
            cwd=str(cwd.resolve()),
            shell=False,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        return CommandResult(list(argv), completed.returncode, completed.stdout, completed.stderr)
