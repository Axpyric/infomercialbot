# autonomous_builder

A local-first Python framework for inspecting, validating, and packaging workspaces.

## Quick Start

```bash
python3 -m pip install -e '.[dev]'
python3 -m autonomous_builder init
python3 -m autonomous_builder inspect .
python3 -m autonomous_builder plan "Build a Python application"
python3 -m autonomous_builder build . --allow-project-code
python3 -m autonomous_builder test --allow-project-code
python3 -m autonomous_builder report --allow-project-code
python3 -m autonomous_builder package
```

## Limitations

The orchestrator does not synthesize applications or automatically repair them.
The legacy `engine` test is quarantined; see `COMPLETION_AUDIT.md`. Commands and
tests are not sandboxed. Review `docs/SECURITY.md` before running untrusted code.
Test execution requires explicit `--allow-project-code` approval; it is not an
isolation boundary.

## License

MIT; see `LICENSE`.
