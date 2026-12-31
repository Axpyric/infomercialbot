# Block Auditor — Initial Implementation

## Purpose

Provide a deterministic first-pass auditor for InfomercialBot evidence blocks. Each audit produces:
- machine-readable JSON containing status, checks, findings, and timestamp;
- human-readable Markdown showing pass/fail checks and plain-language findings.

## Version 1 verification

The auditor checks:
1. Required block fields and basic field types.
2. Zero-based, contiguous sequence numbers.
3. Genesis and subsequent previous-hash links.
4. SHA-256 digest of each canonicalized payload.
5. SHA-256 digest of each canonicalized block body (excluding its own `block_hash`).
6. Duplicate JSON keys, malformed JSON, non-finite numbers, and input-size limits.

Canonical JSON uses sorted keys, compact separators, UTF-8, and rejects NaN/Infinity. Hashes are integrity checks, not proof of authorship.

## Report contract

The JSON report is intended for machines and later pipeline integration. The Markdown report is for operators and reviewers. A failed check makes the overall audit status `FAIL`; reports retain individual check results and findings.

## Explicit limitations

This version does **not** establish that an action was authorized, truthful, safe, or correctly performed. It does not verify Ed25519 signatures, trusted timestamps, external anchors, or WORM storage. Those require separately specified trust roots and policy inputs. A valid hash chain only establishes consistency with the bytes being audited.

## Next gates

- Define and version a strict block schema.
- Add signature verification against externally configured trusted public keys.
- Add independent authorization/policy evidence checks.
- Add tamper-evident storage and key-rotation/revocation handling.
- Run adversarial and property-based tests before production use.
