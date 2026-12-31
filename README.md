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

## Engineering workspace vs. delivered product

GitHub is the version-controlled engineering workspace for blueprints, source code, reviews, tests, and change history. It is not the customer-facing product, advertising marketplace, or Beehive runtime. The deployed website/application is a separate deliverable built from repository source and hosted in an appropriate environment. A commit records a source change; it does not by itself prove deployment, runtime correctness, platform approval, customer adoption, or revenue.

The proposed [Scenario-Driven Sponsorship & Commerce architecture](docs/SCENARIO_DRIVEN_SPONSORSHIP_COMMERCE.md) describes a human-reviewed workflow for scenario-based storytelling, disclosed sponsor profiles, product matching, audience experiments, attribution, and product R&D feedback. It is a design proposal, not an implemented feature.

## Limitations

The orchestrator does not synthesize applications or automatically repair them.
The legacy `engine` test is quarantined; see `COMPLETION_AUDIT.md`. Commands and
tests are not sandboxed. Review `docs/SECURITY.md` before running untrusted code.

## License

MIT; see `LICENSE`.


The [Cohesive Product Experience & Value Demonstration](docs/COHESIVE_PRODUCT_EXPERIENCE.md) specification connects relevant discovery to evidence-backed product demonstrations, professional-use context, transparent pricing, partner offers, and qualified warm-lead handling. It is a blueprint, not implemented functionality.
