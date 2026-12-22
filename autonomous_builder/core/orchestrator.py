from __future__ import annotations

from dataclasses import dataclass

from autonomous_builder.core.bootstrap import BootstrapEngine
from autonomous_builder.core.planner import PlanningEngine
from autonomous_builder.core.state_manager import StateManager
from autonomous_builder.execution.command_runner import CommandRunner
from autonomous_builder.execution.executor import ExecutionEngine
from autonomous_builder.execution.permissions import PermissionPolicy
from autonomous_builder.execution.workspace import WorkspaceManager
from autonomous_builder.intelligence.error_analyzer import ErrorAnalyzer
from autonomous_builder.intelligence.repository_analyzer import RepositoryAnalyzer
from autonomous_builder.packaging.archive_builder import ArchiveBuilder
from autonomous_builder.verification.build_validator import BuildValidator
from autonomous_builder.verification.report_generator import ReportGenerator
from autonomous_builder.verification.test_runner import TestRunner
from config.settings import BuilderSettings


@dataclass
class BuildOutcome:
    passed: bool
    report_path: str
    archive_path: str | None = None
    sha256: str | None = None
    repair_attempts_used: int = 0
    test_retries_used: int = 0


class Orchestrator:
    def __init__(self, settings: BuilderSettings) -> None:
        self.settings = settings
        self.workspace = WorkspaceManager(settings.workspace_root)
        self.policy = PermissionPolicy.from_settings(settings)
        self.audit_log = settings.logs_dir / "audit.jsonl"
        self.state = StateManager(settings.logs_dir / "state.json")
        self.bootstrap = BootstrapEngine(settings)
        self.repo_analyzer = RepositoryAnalyzer()
        self.planner = PlanningEngine()
        self.executor = ExecutionEngine(self.workspace, self.policy, CommandRunner(settings.allowed_commands), self.audit_log)
        self.error_analyzer = ErrorAnalyzer()
        self.validator = BuildValidator()
        self.test_runner = TestRunner()
        self.report_generator = ReportGenerator()
        self.archive_builder = ArchiveBuilder()

    def run_build(
        self,
        objective: str = "Build Python application",
        package: bool = False,
        *,
        allow_project_code: bool = False,
    ) -> BuildOutcome:
        boot = self.bootstrap.run()
        inv = self.repo_analyzer.inspect(self.settings.workspace_root)
        plan = self.planner.create_plan(objective, existing_files=inv.files)
        validation = self.validator.validate(self.settings.workspace_root)
        test_res = self.test_runner.run_tests(
            self.settings.workspace_root,
            allow_project_code=allow_project_code,
        )

        retries_used = 0
        while test_res.executed and not test_res.passed and retries_used < self.settings.max_repair_attempts:
            self.error_analyzer.analyze(test_res.stderr, test_res.stdout, test_res.returncode)
            retries_used += 1
            test_res = self.test_runner.run_tests(
                self.settings.workspace_root,
                allow_project_code=allow_project_code,
            )

        archive_info = None
        if package and validation.passed and test_res.passed:
            arch = self.archive_builder.build_and_verify(self.settings.workspace_root, self.settings.artifacts_dir / "autonomous_builder.zip")
            archive_info = arch.__dict__

        report_path = self.report_generator.generate(
            self.settings.artifacts_dir / "build_report.json",
            objective,
            {"passed": validation.passed, "missing_files": validation.missing_files, "import_errors": validation.import_errors},
            {
                "passed": test_res.passed,
                "executed": test_res.executed,
                "returncode": test_res.returncode,
                "runner": test_res.runner_used,
                "detail": test_res.stderr,
                "test_retries_used": retries_used,
            },
            archive=archive_info,
        )
        self.state.update(plan=plan.to_dict(), last_report=str(report_path), last_archive=archive_info, bootstrap_ok=boot.ok)
        return BuildOutcome(
            passed=validation.passed and test_res.passed,
            report_path=str(report_path),
            archive_path=archive_info["archive_path"] if archive_info else None,
            sha256=archive_info["sha256"] if archive_info else None,
            repair_attempts_used=0,
            test_retries_used=retries_used,
        )
