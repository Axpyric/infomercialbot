# Open Decisions and Architecture Placeholders

**Status:** Unresolved design register  
**Rule:** A placeholder is not an implementation commitment. Record the decision, rationale, evidence, owner, and date before closing it.

| ID | Area | Placeholder / question | Status |
|---|---|---|---|
| DEC-001 | Runtime | Which isolation technology and threat model are required for untrusted code? | OPEN |
| DEC-002 | Protocol | JSON Schema only, or typed models plus generated schemas? | OPEN |
| DEC-003 | Interoperability | Which MCP capabilities are needed, and which tools remain native adapters? | OPEN |
| DEC-004 | Agent federation | Is A2A required for the first release or a later interoperability phase? | OPEN |
| DEC-005 | Identity | Which workload identity and credential issuance model is appropriate? | OPEN |
| DEC-006 | Authorization | Which policies remain local and which, if any, are represented on-chain? | OPEN |
| DEC-007 | Blockchain | Which EVM network, if any, meets cost, finality, governance, and availability needs? | OPEN |
| DEC-008 | Contracts | Upgradeability, emergency pause, multisig, and recovery governance model? | OPEN |
| DEC-009 | Integrity | Canonical manifest format and exact byte ranges covered by each hash? | OPEN |
| DEC-010 | Serialization | Benchmark deterministic CBOR against simpler canonical JSON for manifests. | OPEN |
| DEC-011 | Compression | Benchmark Zstandard; compression must remain optional and preserve original bytes. | OPEN |
| DEC-012 | Hashing | Confirm SHA-256 requirements and future algorithm agility strategy. | OPEN |
| DEC-013 | Signatures | Key custody, rotation, revocation, recovery, and hardware-backed signing model? | OPEN |
| DEC-014 | Evidence | HAKUMADI API, receipt format, retention, and verification contract? | OPEN |
| DEC-015 | Evidence blocks | Manifest schema, Merkle tree construction, inclusion proofs, and master fingerprint format? | OPEN |
| DEC-016 | Access | How are encrypted evidence blocks unlocked without conflating access with ownership or authority? | OPEN |
| DEC-017 | Metadata | Which device, timestamp, and location fields are necessary, consented, and reliable? | OPEN |
| DEC-018 | Privacy | Encryption, redaction, retention, deletion, and on-chain data minimization policy? | OPEN |
| DEC-019 | Memory | Storage backend, indexing, provenance labels, and poisoning defenses? | OPEN |
| DEC-020 | Recovery | Which operations are retryable, idempotent, reversible, or require human approval? | OPEN |
| DEC-021 | Observability | OpenTelemetry deployment, trace retention, and sensitive-data redaction? | OPEN |
| DEC-022 | Legal translation | Which third-party service, jurisdiction coverage, data terms, and human review are required? | DEFERRED |
| DEC-023 | Enterprise | Tenant isolation, administrative roles, data residency, SLOs, and support model? | OPEN |
| DEC-024 | Release | Required audit scope, risk acceptance authority, and release evidence package? | OPEN |

## Required architecture decision record format

Create one ADR per material decision under `docs/architecture/decisions/` when implementation work begins.

Each ADR should contain:

1. ID, title, owner, status, and date.
2. Context and problem statement.
3. Constraints and threat assumptions.
4. Options considered.
5. Decision and rationale.
6. Security, privacy, operational, and cost consequences.
7. Rejected alternatives.
8. Migration and rollback implications.
9. Evidence and tests required to validate the decision.

## Notes

- Prefer established standards where they meet the actual requirement; do not add a protocol or blockchain dependency for appearance.
- Keep local integrity and evidence capture functional during network outages.
- Do not put sensitive evidence or precise location history directly on a public blockchain.
- Treat generated legal terms as drafts requiring review, not as automatic legal validation.
- Preserve the distinction between an artifact fingerprint, an access credential, a signing key, and ownership.
