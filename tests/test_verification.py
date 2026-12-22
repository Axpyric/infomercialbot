from pathlib import Path

import pytest

from autonomous_builder.core.state_manager import StateManager
from autonomous_builder.intelligence.repository_analyzer import RepositoryAnalyzer
from autonomous_builder.verification.build_validator import BuildValidator
from autonomous_builder.verification.report_generator import ReportGenerator
from autonomous_builder.verification.test_runner import TestRunner


def test_repo_analyzer_and_report_generator(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("# Demo", encoding="utf-8")
    inv = RepositoryAnalyzer().inspect(tmp_path)
    assert inv.file_count == 1

    out = ReportGenerator().generate(
        tmp_path / "report.json",
        objective="demo",
        validation={"passed": True},
        test_result={"passed": True, "returncode": 0},
    )
    assert out.exists()
    assert BuildValidator.REQUIRED_FILES


def test_build_validator_checks_target_sources_without_importing_them(tmp_path: Path) -> None:
    root = tmp_path / "workspace"
    for required in BuildValidator.REQUIRED_FILES:
        path = root / required
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")
    for module in BuildValidator.REQUIRED_IMPORTS:
        module_path = root.joinpath(*module.split("."))
        path = module_path / "__init__.py" if module in {"autonomous_builder", "config"} else module_path.with_suffix(".py")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch(exist_ok=True)
        for parent in path.parents:
            if parent == root:
                break
            initializer = parent / "__init__.py"
            initializer.touch(exist_ok=True)
    (root / "autonomous_builder" / "__init__.py").write_text(
        "raise RuntimeError('must not be executed during static validation')\n",
        encoding="utf-8",
    )

    valid_result = BuildValidator().validate(root)

    assert valid_result.passed

    (root / "autonomous_builder" / "__init__.py").write_text("def broken(:\n", encoding="utf-8")
    invalid_result = BuildValidator().validate(root)

    assert not invalid_result.passed
    assert "SyntaxError" in invalid_result.import_errors["autonomous_builder"]


def test_build_validator_rejects_required_file_symlink_outside_workspace(tmp_path: Path) -> None:
    root = tmp_path / "workspace"
    root.mkdir()
    outside = tmp_path / "outside-readme"
    outside.write_text("readme", encoding="utf-8")
    (root / "README.md").symlink_to(outside)

    result = BuildValidator().validate(root)

    assert "README.md" in result.missing_files


def test_build_validator_rejects_required_path_that_is_a_directory(tmp_path: Path) -> None:
    root = tmp_path / "workspace"
    (root / "README.md").mkdir(parents=True)

    result = BuildValidator().validate(root)

    assert "README.md" in result.missing_files


def test_repository_analyzer_exclusions_are_relative_to_target_root(tmp_path: Path) -> None:
    root = tmp_path / "artifacts" / "workspace"
    root.mkdir(parents=True)
    (root / "README.md").write_text("# workspace", encoding="utf-8")

    inventory = RepositoryAnalyzer().inspect(root)

    assert inventory.files == ["README.md"]


def test_test_runner_requires_explicit_project_execution_approval(tmp_path: Path) -> None:
    result = TestRunner().run_tests(tmp_path)

    assert not result.executed
    assert not result.passed
    assert result.runner_used == "not_run"
    assert "not approved" in result.stderr


def test_repository_analyzer_rejects_file_target(tmp_path: Path) -> None:
    target = tmp_path / "not-a-repository"
    target.write_text("file", encoding="utf-8")

    with pytest.raises(NotADirectoryError):
        RepositoryAnalyzer().inspect(target)


def test_reports_and_state_redact_common_secret_assignments(tmp_path: Path) -> None:
    secret = '"token": "do not persist this value"'
    report_path = ReportGenerator().generate(
        tmp_path / "report.json",
        objective=f"Deploy with {secret}",
        validation={"passed": True},
        test_result={"passed": True, "detail": secret},
    )
    state_path = tmp_path / "state.json"
    StateManager(state_path).save({"plan": {"objective": secret}})

    assert "do not persist this value" not in report_path.read_text(encoding="utf-8")
    assert "do not persist this value" not in state_path.read_text(encoding="utf-8")
