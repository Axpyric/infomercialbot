from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from autonomous_builder.core.bootstrap import BootstrapEngine
from config.settings import BuilderSettings

if __name__ == "__main__":
    res = BootstrapEngine(BuilderSettings.from_env(ROOT)).run()
    print(f"Bootstrap ok={res.ok} python={res.python_version}")
    sys.exit(0 if res.ok else 1)
