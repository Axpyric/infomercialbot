from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from autonomous_builder.core.bootstrap import BootstrapEngine
from autonomous_builder.core.orchestrator import Orchestrator
from autonomous_builder.core.planner import PlanningEngine
from autonomous_builder.intelligence.repository_analyzer import RepositoryAnalyzer
from autonomous_builder.packaging.archive_builder import ArchiveBuilder
from autonomous_builder.verification.block_auditor import (
    AuditCheck, AuditResult, BlockAuditor, BlockFormatError, write_audit_reports,
)
from autonomous_builder.verification.build_validator import BuildValidator
from autonomous_builder.verification.report_generator import ReportGenerator
from autonomous_builder.verification.test_runner import TestRunner
from config.settings import BuilderSettings


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="autonomous_builder", description="Permission-gated autonomous builder CLI.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Bootstrap workspace directories and validate settings.")
    p_init.add_argument("--root", default=".", help="Workspace root directory.")

    p_inspect = sub.add_parser("inspect", help="Inspect target repository inventory.")
    p_inspect.add_argument("target", nargs="?", default=".", help="Target directory.")

    p_plan = sub.add_parser("plan", help="Generate a task execution plan for an objective.")
    p_plan.add_argument("objective", help="Development objective.")

    p_build = sub.add_parser("build", help="Run validation, tests, optional repairs, and report.")
    p_build.add_argument("target", nargs="?", default=".", help="Target directory.")
    p_build.add_argument("--objective", default="Build Python application", help="Build objective.")
    p_build.add_argument("--package", action="store_true", help="Also build verified ZIP archive.")

    p_audit = sub.add_parser("audit-blocks", help="Verify evidence-block hashes and generate readable reports.")
    p_audit.add_argument("input", help="JSON file containing an array of evidence blocks.")
    p_audit.add_argument("--json-report", default="artifacts/block_audit.json", help="Machine-readable report path.")
    p_audit.add_argument("--markdown-report", default="artifacts/block_audit.md", help="Human-readable report path.")

    sub.add_parser("test", help="Run the test suite.")
    sub.add_parser("report", help="Generate a JSON build report.")
    sub.add_parser("package", help="Build and verify a clean ZIP archive and SHA-256 checksum.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "init":
        settings = BuilderSettings.from_env(Path(args.root))
        res = BootstrapEngine(settings).run()
        print(json.dumps({"ok": res.ok, "python": res.python_version, "created": res.directories_created}))
        return 0 if res.ok else 1

    if args.command == "inspect":
        inv = RepositoryAnalyzer().inspect(Path(args.target))
        print(json.dumps({"root": inv.root, "file_count": inv.file_count, "tests": inv.test_files}))
        return 0

    if args.command == "plan":
        plan = PlanningEngine().create_plan(args.objective)
        print(json.dumps(plan.to_dict(), indent=2))
        return 0

    if args.command == "build":
        settings = BuilderSettings.from_env(Path(args.target))
        outcome = Orchestrator(settings).run_build(objective=args.objective, package=args.package)
        print(json.dumps(outcome.__dict__, indent=2))
        return 0 if outcome.passed else 1

    if args.command == "audit-blocks":
        try:
            result = BlockAuditor().audit_file(Path(args.input))
        except (BlockFormatError, OSError) as exc:
            result = AuditResult(
                status="FAIL",
                blocks_checked=0,
                checks=[AuditCheck("input", False, str(exc))],
                findings=[f"Audit could not complete: {exc}"],
            )
        machine, human = write_audit_reports(result, Path(args.json_report), Path(args.markdown_report))
        print(json.dumps({"status": result.status, "blocks_checked": result.blocks_checked,
                          "json_report": str(machine), "human_report": str(human)}))
        return 0 if result.passed else 1

    if args.command == "test":
        settings = BuilderSettings.from_env(Path("."))
        res = TestRunner().run_tests(settings.workspace_root)
        print(res.stdout, end="")
        if res.stderr:
            print(res.stderr, file=sys.stderr, end="")
        return res.returncode

    if args.command == "report":
        settings = BuilderSettings.from_env(Path("."))
        val = BuildValidator().validate(settings.workspace_root)
        tr = TestRunner().run_tests(settings.workspace_root)
        out = ReportGenerator().generate(
            settings.artifacts_dir / "build_report.json",
            objective="CLI report",
            validation={"passed": val.passed, "missing_files": val.missing_files, "import_errors": val.import_errors},
            test_result={"passed": tr.passed, "returncode": tr.returncode, "runner": tr.runner_used},
        )
        print(json.dumps({"report": str(out), "passed": val.passed and tr.passed}))
        return 0 if (val.passed and tr.passed) else 1

    if args.command == "package":
        settings = BuilderSettings.from_env(Path("."))
        arch = ArchiveBuilder().build_and_verify(settings.workspace_root, settings.artifacts_dir / "autonomous_builder.zip")
        print(json.dumps(arch.__dict__, indent=2))
        return 0 if arch.verified else 1

    return 2
