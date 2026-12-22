# Workflow

`Orchestrator.run_build()` bootstraps, inspects, plans, validates, runs tests,
reports, and optionally packages an existing workspace. The generation and
rollback helpers are separate; the orchestrator does not call them or repair
failures. Its bounded retry loop only diagnoses and reruns tests.

Install the pytest development dependency to run this project's pytest-style
tests. Running workspace tests requires explicit `--allow-project-code`
approval; that permission is not a sandbox. The unittest fallback does not
run when pytest-style test functions are detected, and an empty unittest
discovery is reported as failure rather than success.
