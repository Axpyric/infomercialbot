from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ZERO_HASH = "0" * 64
_HASH_RE = re.compile(r"^[0-9a-f]{64}$")
DEFAULT_MAX_BYTES = 16 * 1024 * 1024


class BlockFormatError(ValueError):
    """Raised when an audit input is not valid JSON or exceeds safe limits."""


@dataclass
class AuditCheck:
    name: str
    passed: bool
    detail: str


@dataclass
class AuditResult:
    status: str
    blocks_checked: int
    checks: list[AuditCheck] = field(default_factory=list)
    findings: list[str] = field(default_factory=list)
    generated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @property
    def passed(self) -> bool:
        return self.status == "PASS"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def canonical_json(value: Any) -> bytes:
    """Stable UTF-8 JSON representation; rejects NaN and Infinity."""
    try:
        return json.dumps(
            value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise BlockFormatError(f"Value is not canonical-JSON serializable: {exc}") from exc


def calculate_block_hash(block: dict[str, Any]) -> str:
    body = {key: value for key, value in block.items() if key != "block_hash"}
    return hashlib.sha256(canonical_json(body)).hexdigest()


def calculate_payload_hash(payload: Any) -> str:
    return hashlib.sha256(canonical_json(payload)).hexdigest()


def make_block(sequence: int, payload: Any, previous_hash: str = ZERO_HASH,
               block_id: str | None = None) -> dict[str, Any]:
    """Create a deterministic-format block suitable for tests and local prototypes."""
    if isinstance(sequence, bool) or not isinstance(sequence, int) or sequence < 0:
        raise ValueError("sequence must be a non-negative integer")
    if not isinstance(previous_hash, str) or not _HASH_RE.fullmatch(previous_hash):
        raise ValueError("previous_hash must be a lowercase SHA-256 hex digest")
    block: dict[str, Any] = {
        "schema_version": "1.0",
        "block_id": block_id or f"block-{sequence}",
        "sequence": sequence,
        "previous_hash": previous_hash,
        "payload": payload,
        "payload_sha256": calculate_payload_hash(payload),
    }
    block["block_hash"] = calculate_block_hash(block)
    return block


class BlockAuditor:
    REQUIRED_FIELDS = {
        "schema_version", "block_id", "sequence", "previous_hash",
        "payload", "payload_sha256", "block_hash",
    }

    def audit(self, blocks: list[dict[str, Any]]) -> AuditResult:
        checks: list[AuditCheck] = []
        findings: list[str] = []
        if not isinstance(blocks, list) or not blocks:
            return AuditResult("FAIL", 0, [AuditCheck("block_collection", False,
                "Expected a non-empty JSON array of blocks.")],
                ["No auditable blocks were supplied."])

        expected_previous = ZERO_HASH
        valid_count = 0
        for index, block in enumerate(blocks):
            prefix = f"block[{index}]"
            if not isinstance(block, dict):
                checks.append(AuditCheck(f"{prefix}.object", False, "Block must be a JSON object."))
                findings.append(f"Block {index}: not an object.")
                continue

            missing = sorted(self.REQUIRED_FIELDS - block.keys())
            if missing:
                checks.append(AuditCheck(f"{prefix}.schema", False, f"Missing fields: {', '.join(missing)}."))
                findings.append(f"Block {index}: missing required fields.")
                continue
            checks.append(AuditCheck(f"{prefix}.schema", True, "Required fields present."))

            seq = block.get("sequence")
            seq_ok = isinstance(seq, int) and not isinstance(seq, bool) and seq == index
            checks.append(AuditCheck(f"{prefix}.sequence", seq_ok,
                f"Expected sequence {index}; received {seq!r}."))
            if not seq_ok:
                findings.append(f"Block {index}: sequence is invalid or out of order.")

            block_id = block.get("block_id")
            id_ok = isinstance(block_id, str) and bool(block_id.strip())
            checks.append(AuditCheck(f"{prefix}.block_id", id_ok,
                "Block identifier is present." if id_ok else "Block identifier must be a non-empty string."))
            if not id_ok:
                findings.append(f"Block {index}: invalid block identifier.")

            prev = block.get("previous_hash")
            prev_ok = isinstance(prev, str) and bool(_HASH_RE.fullmatch(prev)) and prev == expected_previous
            checks.append(AuditCheck(f"{prefix}.previous_hash", prev_ok,
                "Previous-hash link is valid." if prev_ok else "Previous-hash link is malformed or does not match the prior block."))
            if not prev_ok:
                findings.append(f"Block {index}: previous-hash link failed.")

            try:
                expected_payload_hash = calculate_payload_hash(block.get("payload"))
                payload_ok = block.get("payload_sha256") == expected_payload_hash
            except BlockFormatError:
                payload_ok = False
            checks.append(AuditCheck(f"{prefix}.payload_hash", payload_ok,
                "Payload digest matches." if payload_ok else "Payload digest does not match canonical payload bytes."))
            if not payload_ok:
                findings.append(f"Block {index}: payload integrity check failed.")

            try:
                expected_block_hash = calculate_block_hash(block)
                hash_ok = isinstance(block.get("block_hash"), str) and block["block_hash"] == expected_block_hash
            except BlockFormatError:
                hash_ok = False
            checks.append(AuditCheck(f"{prefix}.block_hash", hash_ok,
                "Block digest matches." if hash_ok else "Block digest does not match canonical block contents."))
            if not hash_ok:
                findings.append(f"Block {index}: block digest verification failed.")

            if seq_ok and id_ok and prev_ok and payload_ok and hash_ok:
                valid_count += 1
            if isinstance(block.get("block_hash"), str) and _HASH_RE.fullmatch(block["block_hash"]):
                expected_previous = block["block_hash"]
            else:
                expected_previous = None  # type: ignore[assignment]

        passed = valid_count == len(blocks) and not findings
        if passed:
            findings.append("All supplied blocks passed structural, sequence, payload, and hash-chain checks.")
        return AuditResult("PASS" if passed else "FAIL", len(blocks), checks, findings)

    def audit_file(self, path: Path, max_bytes: int = DEFAULT_MAX_BYTES) -> AuditResult:
        source = path.resolve()
        if max_bytes <= 0:
            raise ValueError("max_bytes must be positive")
        size = source.stat().st_size
        if size > max_bytes:
            raise BlockFormatError(f"Input is {size} bytes; limit is {max_bytes} bytes.")

        def reject_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
            result: dict[str, Any] = {}
            for key, value in pairs:
                if key in result:
                    raise BlockFormatError(f"Duplicate JSON key: {key}")
                result[key] = value
            return result

        try:
            raw = json.loads(source.read_text(encoding="utf-8"),
                             object_pairs_hook=reject_duplicates,
                             parse_constant=lambda value: (_ for _ in ()).throw(
                                 BlockFormatError(f"Invalid JSON constant: {value}")))
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise BlockFormatError(f"Cannot parse audit input: {exc}") from exc
        if not isinstance(raw, list):
            raise BlockFormatError("Audit input must be a JSON array of blocks.")
        return self.audit(raw)


def write_audit_reports(result: AuditResult, json_path: Path, markdown_path: Path) -> tuple[Path, Path]:
    """Write machine-readable JSON and a concise human-readable Markdown report."""
    json_out, md_out = json_path.resolve(), markdown_path.resolve()
    json_out.parent.mkdir(parents=True, exist_ok=True)
    md_out.parent.mkdir(parents=True, exist_ok=True)
    json_out.write_text(json.dumps(result.to_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    lines = [
        "# Block Audit Report", "",
        f"- **Status:** {result.status}",
        f"- **Blocks checked:** {result.blocks_checked}",
        f"- **Generated:** {result.generated_at}", "",
        "## Findings", "",
    ]
    lines.extend(f"- {finding}" for finding in result.findings)
    lines.extend(["", "## Verification checks", "",
                  "| Check | Result | Detail |", "|---|---|---|"])
    for check in result.checks:
        detail = check.detail.replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {check.name} | {'PASS' if check.passed else 'FAIL'} | {detail} |")
    lines.extend(["", "> Scope: verifies JSON structure, canonical payload digests, block digests, and hash-chain continuity. It does not prove that an action was authorized, truthful, or correctly performed, and it does not verify digital signatures.", ""])
    md_out.write_text("\n".join(lines), encoding="utf-8")
    return json_out, md_out
