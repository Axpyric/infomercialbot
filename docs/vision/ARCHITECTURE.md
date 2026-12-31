# Governed Agent Platform — Architecture Vision

**Status:** Proposed / not implemented  
**Document type:** Architecture skeleton  
**Related:** [Enterprise roadmap](ENTERPRISE_ROADMAP.md) · [Open decisions](OPEN_DECISIONS.md)

## 1. Mission

Evolve the current local-first workspace tooling toward an autonomous agent runtime that accepts a human-defined objective and boundaries, investigates the task, coordinates specialized tools, executes only authorized actions, verifies outcomes, preserves evidence, learns from operational results, and reports what happened.

The human principal retains ultimate authority. The orchestrator may decide and act only within explicitly delegated limits.

## 2. Operating cycle

```text
UNDERSTAND
    -> INVESTIGATE
    -> SOLVE
    -> EVALUATE
    -> DECIDE WITHIN DELEGATED AUTHORITY
    -> EXECUTE
    -> VERIFY
    -> RECOVER / ADAPT WHEN NEEDED
    -> REPORT
    -> PERSIST REUSABLE KNOWLEDGE
```

A successful process exit is not, by itself, proof of task completion. Completion requires defined postconditions and verification evidence.

## 3. Three-plane architecture

### Intelligence plane

- Objective interpretation and context management
- Investigation, planning, and decision support
- Central orchestration of specialized tool capabilities
- Persistent operational knowledge and retrieval
- Reporting and explanation

### Control plane

- Principal and agent identity
- Capability registration and delegation
- Policy evaluation and authorization
- Resource, time, and spending limits
- Approval gates, expiration, and revocation
- Runtime enforcement and isolation

### Evidence plane

- Original artifact preservation
- Input and output fingerprints
- Tool identity, version, configuration, and execution receipts
- Hash-linked event history
- HAKUMADI evidence and provenance integration
- Merkle batching and optional blockchain anchoring
- Independent verification and audit reports

These planes are logical boundaries. They may initially run in one process, but their responsibilities and trust boundaries must remain explicit.

## 4. Orchestrator and specialized tools

InfomercialBot is the coordinator. Tools are specialized capabilities or adapters, not assumed to be independent AI personalities.

Initial capability categories:

- Git and repository operations
- Filesystem and artifact handling
- Research and information retrieval
- Code generation and controlled execution
- Testing and independent verification
- Recovery, rollback, and quarantine
- Memory and knowledge indexing

Every tool should expose a versioned interface describing its identity, capabilities, input contract, output contract, required permissions, side effects, and failure modes.

A tool must not grant itself additional capabilities or bypass the policy enforcement boundary.

## 5. Agent Interaction Protocol (AIP)

All internal and external agent interactions should use a versioned, schema-validated message envelope.

Minimum envelope fields:

- Protocol name and version
- Message ID, correlation ID, and causation ID
- Timestamp
- Sender and recipient identities
- Message type
- Typed payload
- Authorization reference
- Evidence references
- Integrity metadata

Initial message families:

- `OBJECTIVE`
- `PLAN`
- `ACTION_REQUEST`
- `AUTHORIZATION_DECISION`
- `ACTION_RESULT`
- `VERIFICATION`
- `MEMORY_EVENT`
- `ERROR` / `RECOVERY_EVENT`

Reject unknown or invalid message forms by default. Version negotiation and migration rules are future work.

## 6. Delegated authority and smart-contract boundary

A smart contract may provide a tamper-evident, externally inspectable registry for agent registration, delegation references, permission changes, revocation events, budget rules, and evidence commitments.

The contract is not the execution sandbox and cannot directly secure local operating-system actions. A local policy enforcement point must independently validate every consequential action immediately before execution.

Required properties:

- Least privilege and resource-scoped capabilities
- Explicit principal and agent identity binding
- Expiration, nonce/replay protection, and revocation
- Separation between execution and independent verification
- Human approval for destructive, financial, production, or authority-changing actions
- No principal private-key custody by the agent
- Safe behavior during network or chain outages

Blockchain records do not prove that an off-chain action was honest or correct. They prove only that particular data or commitments were recorded and can be checked against the anchor.

## 7. Universal integrity and evidence pipeline

Every incoming artifact and consequential tool invocation should pass through a common integrity wrapper.

```text
CAPTURE ORIGINAL BYTES
    -> IDENTIFY SOURCE AND CONTEXT
    -> HASH INPUT
    -> BUILD INPUT MANIFEST
    -> CHECK AUTHORITY
    -> EXECUTE TOOL
    -> CAPTURE OUTPUTS AND SIDE EFFECTS
    -> HASH OUTPUTS
    -> CREATE EXECUTION RECEIPT
    -> LINK EVENT TO PRIOR EVIDENCE
    -> STORE IN HAKUMADI
    -> BATCH COMMITMENTS
    -> OPTIONALLY ANCHOR ON-CHAIN
```

A receipt should identify at least:

- Execution and correlation IDs
- Principal, agent, tool, and tool version
- Input and output artifact references and hashes
- Relevant configuration and execution parameters
- Authorization decision and policy version
- Start/end times, exit status, and observed side effects
- Verification method, result, and verifier identity
- Previous-event reference and receipt integrity data

Hash raw source bytes before transformation. If serialization or compression is used, record separate hashes for the original artifact and each derived representation. Deterministic CBOR and Zstandard are candidate formats, not locked dependencies.

## 8. Evidence blocks and master fingerprints

Related artifacts, metadata, tool events, and receipts may be grouped into a logical evidence block.

The block manifest should reference:

- Original artifacts
- Tool inputs and outputs
- Timestamps and source provenance
- Device and environment metadata, when available and authorized
- Location metadata, only when explicitly enabled and appropriately sourced
- Authorization records
- Execution receipts
- Verification results

A Merkle root or other defined commitment can provide one master fingerprint for the block while preserving individual verification paths.

Keep these concepts separate:

- **Master fingerprint:** identifies the committed evidence set.
- **Access credential:** permits authorized decryption or retrieval of protected contents.
- **Digital signature:** verifies that a trusted key signed a defined record.
- **Ownership and authority:** remain governed by separate identity, policy, and legal controls.

A fingerprint is not a secret key. A decryption key must not be derived directly from public file hashes. Sensitive location and device metadata should remain encrypted off-chain; publish only the minimum commitment and authorization data needed.

## 9. Memory, provenance, and evidence states

Memory should retain searchable operational knowledge, including decisions, evidence references, successful approaches, failed approaches, and recovery rationale.

Every stored assertion should distinguish observation from interpretation and confidence. Suggested evidence lifecycle:

`KNOWN -> VARIANT -> SHADOW -> INVESTIGATING -> RESOLVED`

Use explicit source references and concise searchable tags for stage, failure mode, trigger, trust boundary, impact, detectability, severity, confidence, and status.

Memory retrieval must not convert untrusted documents or tool output into privileged instructions. Treat retrieved content as data unless independently authorized.

## 10. Recovery and failure handling

- Preserve the pre-operation state where feasible.
- Record failed attempts and partial side effects.
- Quarantine suspicious artifacts or workspaces.
- Diagnose before retrying.
- Make retries bounded and idempotent where possible.
- Require approval for destructive rollback or irreversible recovery.
- Verify the recovered state independently.
- Report unresolved conditions rather than masking them.

## 11. Optional integrations

- Third-party legal translation: optionally convert reviewed smart-contract behavior into draft human-readable terms. It must not silently alter deployed code or replace qualified legal review.
- External agent protocols and tool protocols: evaluate MCP and A2A where interoperability requirements justify them.
- Observability: evaluate OpenTelemetry-compatible traces, metrics, and structured logs.
- Identity: evaluate established OAuth 2.0 / OpenID Connect patterns where external identity delegation is required.

## 12. Non-goals for this skeleton

This document does not claim that the project currently provides:

- Autonomous natural-language application generation
- Automatic code repair
- A secure command sandbox
- Production smart contracts or blockchain deployment
- Cryptographic key custody or hardware security module integration
- Complete audit logging or tamper-proof local storage
- Legal advice or enforceable generated terms
- Enterprise certification or production readiness

See the roadmap and open-decision register before implementing any of these capabilities.
