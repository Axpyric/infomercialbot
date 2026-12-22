from __future__ import annotations

from pathlib import Path


class WorkspaceBoundaryError(PermissionError):
    pass


class WorkspaceManager:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()

    def resolve_path(self, relative_or_path: str | Path) -> Path:
        candidate = Path(relative_or_path)
        resolved = candidate.resolve() if candidate.is_absolute() else (self.root / candidate).resolve()
        if resolved != self.root and self.root not in resolved.parents:
            raise WorkspaceBoundaryError(f"Path outside workspace boundary: {relative_or_path}")
        return resolved
