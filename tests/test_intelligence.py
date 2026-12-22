import json

from autonomous_builder.execution.workspace import WorkspaceManager
from autonomous_builder.intelligence.code_generator import CodeGenerator
from autonomous_builder.intelligence.error_analyzer import ErrorAnalyzer


def test_code_generator_writes_valid_jsonl_audit_entry(tmp_path) -> None:
    generator = CodeGenerator(WorkspaceManager(tmp_path), tmp_path / "logs" / "audit.jsonl")

    generator.write_python_file("src/generated.py", "VALUE = 1\n")

    lines = (tmp_path / "logs" / "audit.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["relative_path"] == "src/generated.py"


def test_error_analyzer_handles_multiline_diagnostics() -> None:
    diagnosis = ErrorAnalyzer().analyze("", "SyntaxError: invalid syntax\nline 2")

    assert diagnosis.category == "syntax_error"
