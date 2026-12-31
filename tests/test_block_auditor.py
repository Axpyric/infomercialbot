import json
from pathlib import Path

import pytest

from autonomous_builder.verification.block_auditor import (
    BlockAuditor, BlockFormatError, make_block, write_audit_reports,
)


def chain():
    first = make_block(0, {"action": "inspect", "status": "success"})
    second = make_block(1, {"action": "verify", "status": "success"},
                        previous_hash=first["block_hash"])
    return [first, second]


def test_valid_chain_passes() -> None:
    result = BlockAuditor().audit(chain())
    assert result.passed
    assert result.blocks_checked == 2


def test_payload_tampering_fails() -> None:
    blocks = chain()
    blocks[0]["payload"]["status"] = "forged"
    result = BlockAuditor().audit(blocks)
    assert not result.passed
    assert any("payload integrity" in item for item in result.findings)


def test_block_field_tampering_fails() -> None:
    blocks = chain()
    blocks[0]["block_id"] = "changed"
    result = BlockAuditor().audit(blocks)
    assert not result.passed


def test_broken_chain_link_fails() -> None:
    blocks = chain()
    blocks[1]["previous_hash"] = "f" * 64
    blocks[1]["block_hash"] = "0" * 64
    result = BlockAuditor().audit(blocks)
    assert not result.passed


def test_sequence_boolean_is_rejected() -> None:
    blocks = chain()
    blocks[0]["sequence"] = False
    result = BlockAuditor().audit(blocks)
    assert not result.passed


def test_empty_and_non_object_collections_fail() -> None:
    auditor = BlockAuditor()
    assert not auditor.audit([]).passed
    assert not auditor.audit([None]).passed


def test_file_parser_rejects_duplicate_keys(tmp_path: Path) -> None:
    source = tmp_path / "blocks.json"
    source.write_text('[{"sequence":0,"sequence":1}]', encoding="utf-8")
    with pytest.raises(BlockFormatError, match="Duplicate JSON key"):
        BlockAuditor().audit_file(source)


def test_file_parser_enforces_size_limit(tmp_path: Path) -> None:
    source = tmp_path / "blocks.json"
    source.write_text("[]", encoding="utf-8")
    with pytest.raises(BlockFormatError, match="limit"):
        BlockAuditor().audit_file(source, max_bytes=1)


def test_reports_are_machine_and_human_readable(tmp_path: Path) -> None:
    result = BlockAuditor().audit(chain())
    machine, human = write_audit_reports(
        result, tmp_path / "audit.json", tmp_path / "audit.md")
    payload = json.loads(machine.read_text(encoding="utf-8"))
    assert payload["status"] == "PASS"
    assert "Block Audit Report" in human.read_text(encoding="utf-8")
    assert "does not prove" in human.read_text(encoding="utf-8")


def test_non_finite_payload_is_rejected() -> None:
    with pytest.raises(BlockFormatError):
        make_block(0, {"value": float("nan")})
