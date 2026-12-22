from pathlib import Path

from autonomous_builder.intelligence.repository_analyzer import RepositoryAnalyzer
from autonomous_builder.verification.build_validator import BuildValidator
from autonomous_builder.verification.report_generator import ReportGenerator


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
