from __future__ import annotations

from dataclasses import dataclass, field

from autonomous_builder.core.task_manager import Task, TaskManager


@dataclass
class ExecutionPlan:
    objective: str
    tasks: list[Task] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "objective": self.objective,
            "tasks": [
                {
                    "task_id": t.task_id,
                    "title": t.title,
                    "description": t.description,
                    "depends_on": list(t.depends_on),
                    "status": t.status.value,
                }
                for t in self.tasks
            ],
        }


class PlanningEngine:
    def create_plan(self, objective: str, existing_files: list[str] | None = None) -> ExecutionPlan:
        clean_obj = objective.strip() or "Build Python application"
        has_tests = any("test" in f.lower() for f in (existing_files or []))
        tasks = [
            Task("T1_BOOTSTRAP", "Bootstrap workspace", "Verify Python environment, directories, and configuration.", []),
            Task("T2_INSPECT", "Inspect repository", "Inventory files, configuration, dependencies, and test setup.", ["T1_BOOTSTRAP"]),
            Task("T3_GENERATE", "Generate or update modules", f"Implement modules for objective: {clean_obj}", ["T2_INSPECT"]),
            Task(
                "T4_VERIFY",
                "Run verification suite",
                "Execute tests, check imports, and validate build artifacts." + (" (existing tests detected)" if has_tests else ""),
                ["T3_GENERATE"],
            ),
            Task("T5_PACKAGE", "Package verified archive", "Build clean ZIP archive and SHA-256 checksum.", ["T4_VERIFY"]),
        ]
        return ExecutionPlan(objective=clean_obj, tasks=tasks)

    def to_task_manager(self, plan: ExecutionPlan) -> TaskManager:
        return TaskManager(plan.tasks)
