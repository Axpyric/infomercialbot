# Agent Platform Vision

**Status:** Vision skeleton / planning branch  
**Branch:** `vision/enterprise-agent-skeleton`  
**Baseline:** `main`  
**Implementation status:** Proposed architecture only; capabilities described here are not claimed to exist.

This directory records the intended direction for evolving the current local-first workspace inspection and packaging project toward a governed autonomous-agent platform.

## Documents

- [Architecture vision](ARCHITECTURE.md) — system boundaries, operating cycle, tool orchestration, authority, integrity, evidence, memory, and recovery.
- [Enterprise roadmap](ENTERPRISE_ROADMAP.md) — staged implementation sequence and release gates.
- [Open decisions and placeholders](OPEN_DECISIONS.md) — unresolved design choices and traceable expansion points.

## Scope guardrails

1. This branch documents a future direction; it does not represent a completed implementation.
2. Existing behavior and limitations on `main` remain authoritative until changed, tested, and documented in implementation commits.
3. No smart contract, blockchain integration, cryptographic key service, sandbox, or enterprise protocol integration is implied to be implemented by these documents.
4. Security boundaries must be enforced by runtime policy and isolation, not by prompts or blockchain records alone.
5. Preserve original artifacts and evidence. Do not silently overwrite, delete, or transform source material.
6. Keep the local-first workflow useful when external services or blockchain networks are unavailable.

## Intended outcome

A human-governed agent runtime that can coordinate specialized tools, operate within delegated authority, preserve verifiable execution provenance, recover safely from failures, and produce auditable reports.
