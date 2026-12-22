from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ErrorDiagnosis:
    component: str
    category: str
    summary: str
    suggested_fix: str
    auto_repairable: bool


class ErrorAnalyzer:
    def analyze(self, stderr: str, stdout: str = "", exit_code: int = 1) -> ErrorDiagnosis:
        combined = f"{stderr}\n{stdout}".strip().lower()
        if "modulenotfounderror" in combined or "importerror" in combined:
            return ErrorDiagnosis("verification/imports", "import_error", "Missing module or import path mismatch.", "Ensure root is on sys.path.", True)
        if "syntaxerror" in combined:
            return ErrorDiagnosis("intelligence/code_generator", "syntax_error", "Syntax error in Python file.", "Rollback and regenerate valid AST.", True)
        if "permissiondenied" in combined or "permission error" in combined:
            return ErrorDiagnosis("execution/permissions", "permission_denied", "Blocked by permission policy.", "Grant explicit approval.", False)
        return ErrorDiagnosis("verification/test_runner", "test_failure", f"Command failed with exit code {exit_code}.", "Inspect traceback.", False)
