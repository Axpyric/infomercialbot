from __future__ import annotations

from pathlib import Path

from autonomous_builder.execution.command_runner import CommandResult, CommandRunner


class LocalRepositoryAdapter:
    def __init__(self, repo_path: Path, runner: CommandRunner | None = None) -> None:
        self.repo_path = repo_path.resolve()
        self.runner = runner or CommandRunner()

    def is_git_repo(self) -> bool:
        return (self.repo_path / ".git").exists()

    def status(self) -> CommandResult:
        return self.runner.run(["git", "status", "--short"], cwd=self.repo_path)
