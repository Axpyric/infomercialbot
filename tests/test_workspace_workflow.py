import json
import shutil
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

from autonomous_builder.core.orchestrator import Orchestrator
from autonomous_builder.execution.workspace import WorkspaceManager
from autonomous_builder.intelligence.code_generator import CodeGenerator
from autonomous_builder.intelligence.error_analyzer import ErrorAnalyzer
from config.settings import BuilderSettings


def test_workspace_validation_generation_rollback_and_packaging(tmp_path: Path) -> None:
    project = Path(__file__).resolve().parent.parent
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    for package in ("autonomous_builder", "config"):
        shutil.copytree(
            project / package,
            workspace / package,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    for filename in ("README.md", "pyproject.toml"):
        shutil.copy2(project / filename, workspace / filename)

    generator = CodeGenerator(WorkspaceManager(workspace))
    calculator = "def add(a, b):\n    return a + b\n"
    generator.write_python_file("calculator.py", calculator)
    generator.write_python_file("calculator.py", "def add(a, b):\n    return 0\n", overwrite=True)
    diagnosis = ErrorAnalyzer().analyze("AssertionError: incorrect result")
    assert diagnosis.category == "test_failure"
    assert generator.rollback_last()
    assert (workspace / "calculator.py").read_text(encoding="utf-8") == calculator

    generator.write_python_file(
        "tests/test_calculator.py",
        "import unittest\n"
        "from calculator import add\n\n"
        "class CalculatorTests(unittest.TestCase):\n"
        "    def test_add(self):\n"
        "        self.assertEqual(add(2, 3), 5)\n",
    )
    settings = BuilderSettings(
        workspace_root=workspace,
        artifacts_dir=workspace / "artifacts",
        logs_dir=workspace / "logs",
        max_repair_attempts=0,
    )
    outcome = Orchestrator(settings).run_build(
        "Validate calculator workspace",
        package=True,
        allow_project_code=True,
    )
    assert outcome.passed
    assert outcome.archive_path is not None
    report = json.loads(Path(outcome.report_path).read_text(encoding="utf-8"))
    assert report["validation"]["passed"]
    assert report["tests"]["passed"]
    assert report["tests"]["test_retries_used"] == 0
    assert report["archive"]["verified"]
    assert outcome.repair_attempts_used == 0

    extracted = tmp_path / "extracted"
    with ZipFile(outcome.archive_path) as archive:
        assert archive.testzip() is None
        assert "autonomous_builder/calculator.py" in archive.namelist()
        assert "autonomous_builder/tests/test_calculator.py" in archive.namelist()
        archive.extractall(extracted)
    result = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_calculator.py", "-v"],
        cwd=extracted / "autonomous_builder",
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "Ran 1 test" in result.stderr
