# Enterprise Roadmap and Release Placeholders

**Status:** Planning only  
**Purpose:** Reserve traceable work items for extending the vision into an implementation and eventual enterprise release.

No item below is complete merely because it appears in this document. Close an item only with implementation references, tests, evidence, and review.

## Stage 0 — Vision skeleton

**Goal:** Keep the intended architecture documented without overstating current capabilities.

- [ ] VSN-001: Review architecture vision against current repository behavior.
- [ ] VSN-002: Maintain a clear boundary between implemented behavior and proposed capability.
- [ ] VSN-003: Create architecture decision records for material design choices.
- [ ] VSN-004: Map each future capability to an owner, dependency, test strategy, and acceptance criterion.

**Exit gate:** Vision documentation reviewed; no unsupported implementation claims.

## Stage 1 — AIP and tool contracts

- [ ] AIP-001: Define versioned JSON Schemas for all message families.
- [ ] AIP-002: Implement strict validation and rejection of malformed messages.
- [ ] AIP-003: Define correlation, causation, idempotency, timeout, and retry semantics.
- [ ] TOOL-001: Define a universal tool interface and capability declaration.
- [ ] TOOL-002: Define tool identity, version, configuration, side-effect, and failure metadata.
- [ ] TOOL-003: Add contract tests for every adapter.

**Exit gate:** Invalid requests fail closed; tool contracts are testable and versioned.

## Stage 2 — Policy and execution control

- [ ] AUTH-001: Define principal, agent, and workload identity model.
- [ ] AUTH-002: Implement least-privilege capability policies scoped to resources.
- [ ] AUTH-003: Enforce authorization at the execution boundary, not only in the planner.
- [ ] AUTH-004: Implement expiration, revocation, nonce/replay protection, and approval records.
- [ ] RUN-001: Isolate untrusted code and workspaces with OS/container-level controls.
- [ ] RUN-002: Apply resource limits, timeouts, network restrictions, and filesystem boundaries.
- [ ] RUN-003: Define safe handling for secrets and credentials.

**Exit gate:** Adversarial tests demonstrate that unauthorized operations cannot execute and isolation boundaries hold.

## Stage 3 — Integrity and evidence

- [ ] INT-001: Preserve original bytes and hash before transformations.
- [ ] INT-002: Define canonical manifests and deterministic serialization.
- [ ] INT-003: Benchmark streaming hashing and optional compression for large artifacts.
- [ ] INT-004: Implement hash-linked execution receipts.
- [ ] INT-005: Implement Merkle batching with inclusion-proof verification.
- [ ] INT-006: Integrate HAKUMADI evidence and provenance interfaces.
- [ ] INT-007: Define evidence retention, privacy, and access-control policies.
- [ ] INT-008: Test tampering, truncation, replay, missing events, and mismatched manifests.

**Exit gate:** Independent verifier can validate artifacts, receipts, event continuity, and Merkle proofs.

## Stage 4 — Blockchain authority and anchoring

- [ ] CHAIN-001: Decide whether on-chain authority is necessary for the target deployment.
- [ ] CHAIN-002: Specify contract roles, delegation, expiry, revocation, and upgrade governance.
- [ ] CHAIN-003: Define the off-chain enforcement adapter and fail-closed behavior.
- [ ] CHAIN-004: Prototype evidence-root anchoring on a test network.
- [ ] CHAIN-005: Evaluate fees, chain outages, finality, privacy, and recovery.
- [ ] CHAIN-006: Obtain independent smart-contract security review before production use.

**Exit gate:** Testnet prototype and independent review completed; no private keys exposed to agent processes.

## Stage 5 — Memory, recovery, and observability

- [ ] MEM-001: Implement searchable operational memory with evidence references.
- [ ] MEM-002: Separate observations, inferences, hypotheses, and unresolved claims.
- [ ] MEM-003: Defend memory retrieval against poisoning and instruction injection.
- [ ] REC-001: Implement bounded retries, quarantine, rollback planning, and recovery verification.
- [ ] OBS-001: Add structured logs, traces, metrics, and correlation IDs.
- [ ] OBS-002: Define privacy-aware retention and redaction rules.

**Exit gate:** Failures are diagnosable, recoveries are independently checked, and operations are traceable end to end.

## Stage 6 — Enterprise interoperability

- [ ] ENT-001: Evaluate MCP for tool interoperability.
- [ ] ENT-002: Evaluate A2A for independent agent-to-agent communication.
- [ ] ENT-003: Evaluate OAuth 2.0 / OIDC for delegated identity and access.
- [ ] ENT-004: Evaluate OpenTelemetry for distributed observability.
- [ ] ENT-005: Define tenant isolation, administrative boundaries, and data residency requirements.
- [ ] ENT-006: Define integration compatibility and deprecation policy.
- [ ] ENT-007: Define service-level objectives and operational support model.

**Exit gate:** Interoperability and tenant-boundary tests pass; documented operational support exists.

## Stage 7 — Enterprise release candidate

- [ ] REL-001: Threat model and security architecture review completed.
- [ ] REL-002: Independent penetration test and remediation completed.
- [ ] REL-003: Dependency, container, secret, and software-supply-chain scans completed.
- [ ] REL-004: Unit, integration, contract, adversarial, load, and recovery suites pass.
- [ ] REL-005: Backup, restore, incident response, and key-rotation procedures tested.
- [ ] REL-006: Privacy, retention, legal, and third-party service reviews completed.
- [ ] REL-007: SBOM, release provenance, signed artifacts, and reproducible build evidence published.
- [ ] REL-008: Operator documentation, deployment guide, and rollback procedure approved.
- [ ] REL-009: Release owner signs the production-readiness decision.

**Exit gate:** All critical findings resolved or formally risk-accepted by the accountable owner. Release status is evidence-based.

## Release labels

- `VISION`: architecture proposal only.
- `PROTOTYPE`: experimental implementation; not production-ready.
- `INTERNAL`: controlled internal use with documented limitations.
- `RC`: release candidate undergoing formal validation.
- `ENTERPRISE`: release gates met and operational ownership established.

Do not apply an enterprise release label based on documentation completeness alone.
