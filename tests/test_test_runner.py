from __future__ import annotations

import subprocess
from pathlib import Path

from autonomous_builder.verification.test_runner import TestRunner


def test_test_runner_rejects_external_test_directory_before_subprocess(tmp_path: Path, monkeypatch) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()

    def unexpected_subprocess(*args, **kwargs):
        raise AssertionError("Subprocess must not run for an external test directory.")

    monkeypatch.setattr(subprocess, "run", unexpected_subprocess)

    result = TestRunner().run_tests(workspace, "../outside", allow_project_code=True)

    assert not result.executed
    assert "outside" in result.stderr


def test_test_runner_refuses_unittest_fallback_for_pytest_style_tests(tmp_path: Path, monkeypatch) -> None:
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_sample.py").write_text(
        "raise RuntimeError('must not be imported during discovery')\n"
        "def test_sample():\n    pass\n",
        encoding="utf-8",
    )
    calls = []

    def pytest_unavailable(*args, **kwargs):
        calls.append(args[0])
        return subprocess.CompletedProcess(args[0], 1, "", "pytest unavailable")

    monkeypatch.setattr(subprocess, "run", pytest_unavailable)

    result = TestRunner().run_tests(tmp_path, allow_project_code=True)

    assert not result.executed
    assert "Pytest-style tests are present" in result.stderr
    assert len(calls) == 1


def test_test_runner_does_not_report_zero_unittest_discovery_as_pass(tmp_path: Path, monkeypatch) -> None:
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_empty.py").write_text("VALUE = 1\n", encoding="utf-8")
    calls = iter(
        (
            subprocess.CompletedProcess(["python", "-m", "pytest", "--version"], 1, "", ""),
            subprocess.CompletedProcess(
                ["python", "-m", "unittest"],
                0,
                "",
                "Ran 0 tests in 0.000s\n\nOK\n",
            ),
        )
    )
    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: next(calls))

    result = TestRunner().run_tests(tmp_path, allow_project_code=True)

    assert result.executed
    assert not result.passed
    assert "No unittest tests were discovered" in result.stderr


def test_test_runner_redacts_common_secret_output(tmp_path: Path, monkeypatch) -> None:
    tests = tmp_path / "tests"
    tests.mkdir()
    calls = iter(
        (
            subprocess.CompletedProcess(["python", "-m", "pytest", "--version"], 0, "pytest 9", ""),
            subprocess.CompletedProcess(["python", "-m", "pytest"], 1, "token=secret-value", ""),
        )
    )
    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: next(calls))

    result = TestRunner().run_tests(tmp_path, allow_project_code=True)

    assert result.executed
    assert "secret-value" not in result.stdout
    assert "[REDACTED]" in result.stdout
