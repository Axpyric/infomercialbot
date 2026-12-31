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

## Product and business-development direction

The proposed [Scenario-Driven Sponsorship & Commerce architecture](docs/SCENARIO_DRIVEN_SPONSORSHIP_COMMERCE.md) describes a human-reviewed workflow for scenario-based storytelling, disclosed sponsor profiles, product matching, audience experiments, attribution, and product R&D feedback. It is a design proposal, not an implemented feature.

## Limitations

The orchestrator does not synthesize applications or automatically repair them.
The legacy `engine` test is quarantined; see `COMPLETION_AUDIT.md`. Commands and
tests are not sandboxed. Review `docs/SECURITY.md` before running untrusted code.

## License

MIT; see `LICENSE`.
