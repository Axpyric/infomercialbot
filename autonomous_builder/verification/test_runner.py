from __future__ import annotations

import ast
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from autonomous_builder.core.redaction import redact_sensitive_values


@dataclass
class TestRunResult:
    returncode: int
    stdout: str
    stderr: str
    runner_used: str
    executed: bool = True

    @property
    def passed(self) -> bool:
        return self.executed and self.returncode == 0


class TestRunner:
    def run_tests(
        self,
        repo_root: Path,
        tests_dir: str = "tests",
        *,
        allow_project_code: bool = False,
    ) -> TestRunResult:
        if not allow_project_code:
            return TestRunResult(
                returncode=126,
                stdout="",
                stderr="Project test execution was not approved.",
                runner_used="not_run",
                executed=False,
            )

        root = repo_root.resolve()
        try:
            tests_root = (root / tests_dir).resolve()
        except (OSError, RuntimeError) as exc:
            return TestRunResult(
                returncode=2,
                stdout="",
                stderr=f"Could not resolve test directory: {exc}",
                runner_used="not_run",
                executed=False,
            )
        if tests_root != root and root not in tests_root.parents:
            return TestRunResult(
                returncode=2,
                stdout="",
                stderr="Test directory resolves outside the target workspace.",
                runner_used="not_run",
                executed=False,
            )
        if not tests_root.is_dir():
            return TestRunResult(
                returncode=2,
                stdout="",
                stderr=f"Test directory does not exist: {tests_root}",
                runner_used="not_run",
                executed=False,
            )
        for path in tests_root.rglob("*"):
            if path.is_symlink():
                try:
                    path.resolve(strict=True).relative_to(root)
                except (OSError, RuntimeError, ValueError):
                    return TestRunResult(
                        returncode=2,
                        stdout="",
                        stderr=f"Test path resolves outside the target workspace: {path}",
                        runner_used="not_run",
                        executed=False,
                    )

        probe = subprocess.run([sys.executable, "-m", "pytest", "--version"], capture_output=True, text=True, check=False)
        if probe.returncode == 0:
            relative_tests_root = tests_root.relative_to(root)
            res = subprocess.run(
                [sys.executable, "-m", "pytest", str(relative_tests_root), "-q"],
                cwd=str(root),
                capture_output=True,
                text=True,
                check=False,
            )
            return TestRunResult(
                res.returncode,
                redact_sensitive_values(res.stdout),
                redact_sensitive_values(res.stderr),
                "pytest",
            )
        if self._contains_pytest_functions(tests_root, root):
            return TestRunResult(
                returncode=2,
                stdout="",
                stderr="Pytest-style tests are present; refusing unittest fallback because it would skip them.",
                runner_used="not_run",
                executed=False,
            )
        relative_tests_root = tests_root.relative_to(root)
        res = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(relative_tests_root), "-v"],
            cwd=str(root),
            capture_output=True,
            text=True,
            check=False,
        )
        output = f"{res.stdout}\n{res.stderr}"
        match = re.search(r"\bRan\s+(\d+)\s+tests?\b", output)
        if match is None or int(match.group(1)) == 0:
            detail = res.stderr.rstrip()
            detail += "\nNo unittest tests were discovered; refusing a success-shaped empty run."
            return TestRunResult(
                1,
                redact_sensitive_values(res.stdout),
                redact_sensitive_values(detail),
                "unittest",
                executed=True,
            )
        return TestRunResult(
            res.returncode,
            redact_sensitive_values(res.stdout),
            redact_sensitive_values(res.stderr),
            "unittest",
        )

    @staticmethod
    def _contains_pytest_functions(tests_root: Path, workspace_root: Path) -> bool:
        test_files = set(tests_root.rglob("test*.py")) | set(tests_root.rglob("*_test.py"))
        for path in sorted(test_files):
            if path.is_symlink():
                continue
            try:
                path.resolve(strict=True).relative_to(workspace_root)
                tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            except (OSError, RuntimeError, UnicodeError, SyntaxError, ValueError):
                return True
            if any(
                isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_")
                for node in tree.body
            ):
                return True
            if any(
                isinstance(node, ast.ClassDef)
                and node.name.startswith("Test")
                and any(
                    isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and method.name.startswith("test_")
                    for method in node.body
                )
                and not any(
                    (isinstance(base, ast.Name) and base.id == "TestCase")
                    or (isinstance(base, ast.Attribute) and base.attr == "TestCase")
                    for base in node.bases
                )
                for node in tree.body
            ):
                return True
        return False
