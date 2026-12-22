# Completion audit

## Canonical source

The canonical release source is the clean `canonical-autonomous-builder`
snapshot made from the accessible `/root/autonomous_builder` project, which
originated from the uploaded source archive. Other copies and archives are
read-only inputs or backups and are not release sources.

## Legacy compatibility: quarantined

The original `tests/test_builder.py` imports `engine.*` from the legacy builder.
The source archive contains neither that test nor the legacy engine package.
The legacy test is quarantined outside the release, not deleted or migrated.
Installing pytest cannot restore those modules, and legacy compatibility is
not validated or claimed.

## Integration scope

`Orchestrator.run_build()` inspects and validates an existing workspace, runs
its tests, and optionally packages it. It does not generate an application
from an objective or apply automatic repairs. The workspace workflow test
uses `CodeGenerator` explicitly and exercises rollback separately.

The build validator checks required files in the target workspace but imports
modules in the current Python process, so its import checks do not prove that
the target workspace's modules are the ones imported.
