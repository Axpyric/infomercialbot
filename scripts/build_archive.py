from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from autonomous_builder.packaging.archive_builder import ArchiveBuilder
from config.settings import BuilderSettings

if __name__ == "__main__":
    settings = BuilderSettings.from_env(ROOT)
    res = ArchiveBuilder().build_and_verify(ROOT, settings.artifacts_dir / "autonomous_builder.zip")
    print(f"Archive={res.archive_path} sha256={res.sha256} verified={res.verified}")
    sys.exit(0 if res.verified else 1)
