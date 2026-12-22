from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from autonomous_builder.verification.test_runner import TestRunner

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run project tests.")
    parser.add_argument(
        "--allow-project-code",
        action="store_true",
        help="Approve executing the workspace's tests.",
    )
    args = parser.parse_args()
    res = TestRunner().run_tests(ROOT, allow_project_code=args.allow_project_code)
    print(res.stdout, end="")
    if res.stderr:
        print(res.stderr, file=sys.stderr, end="")
    sys.exit(res.returncode)
