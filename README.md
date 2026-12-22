# autonomous_builder

A local-first Python framework for inspecting, validating, and packaging workspaces.

## Quick Start

```bash
python3 -m pip install -e '.[dev]'
python3 -m autonomous_builder init
python3 -m autonomous_builder inspect .
python3 -m autonomous_builder plan "Build a Python application"
python3 -m autonomous_builder build .
python3 -m autonomous_builder test
python3 -m autonomous_builder report
python3 -m autonomous_builder package
```

## Limitations

The orchestrator does not synthesize applications or automatically repair them.
The legacy `engine` test is quarantined; see `COMPLETION_AUDIT.md`. Commands and
tests are not sandboxed. Review `docs/SECURITY.md` before running untrusted code.

## License

MIT; see `LICENSE`.
