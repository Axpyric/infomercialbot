from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class TestRunResult:
    # This is a result model, not a pytest test class.
    __test__ = False

    returncode: int
    stdout: str
    stderr: str
    runner_used: str

    @property
    def passed(self) -> bool:
        return self.returncode == 0


class TestRunner:
    def run_tests(self, repo_root: Path, tests_dir: str = "tests") -> TestRunResult:
        root = repo_root.resolve()
        probe = subprocess.run([sys.executable, "-m", "pytest", "--version"], capture_output=True, text=True, check=False)
        if probe.returncode == 0:
            res = subprocess.run([sys.executable, "-m", "pytest", tests_dir, "-q"], cwd=str(root), capture_output=True, text=True, check=False)
            return TestRunResult(res.returncode, res.stdout, res.stderr, "pytest")
        res = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", tests_dir, "-v"], cwd=str(root), capture_output=True, text=True, check=False)
        return TestRunResult(res.returncode, res.stdout, res.stderr, "unittest")
