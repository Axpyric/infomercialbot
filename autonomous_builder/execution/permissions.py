from __future__ import annotations

from dataclasses import dataclass

from config.settings import BuilderSettings


class PermissionDeniedError(PermissionError):
    pass


@dataclass(frozen=True)
class PermissionPolicy:
    allow_network: bool = False
    allow_git_push: bool = False
    allow_destructive: bool = False

    @classmethod
    def from_settings(cls, settings: BuilderSettings) -> "PermissionPolicy":
        return cls(settings.allow_network, settings.allow_git_push, settings.allow_destructive)

    def check(self, operation: str) -> None:
        op = operation.lower()
        if op == "network" and not self.allow_network:
            raise PermissionDeniedError("Network access requires explicit approval.")
        if op == "git_push" and not self.allow_git_push:
            raise PermissionDeniedError("Git push requires explicit approval.")
        if op == "destructive" and not self.allow_destructive:
            raise PermissionDeniedError("Destructive operation requires explicit approval.")
