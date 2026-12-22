from autonomous_builder.core.planner import PlanningEngine
from autonomous_builder.core.task_manager import TaskStatus


def test_planner_generates_ordered_tasks() -> None:
    plan = PlanningEngine().create_plan("Build a CLI tool")
    assert len(plan.tasks) == 5
    tm = PlanningEngine().to_task_manager(plan)
    assert [t.task_id for t in tm.ready_tasks()] == ["T1_BOOTSTRAP"]
    tm.mark_status("T1_BOOTSTRAP", TaskStatus.COMPLETED)
    assert [t.task_id for t in tm.ready_tasks()] == ["T2_INSPECT"]
