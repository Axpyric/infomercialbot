from __future__ import annotations

import hashlib
import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

EXCLUDED_PARTS = {
    ".git",
    "__pycache__",
    ".pytest_cache",
    "venv",
    ".venv",
    "build",
    "dist",
    ".eggs",
    "artifacts",
    "logs",
}
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".env", ".log", ".pem", ".key", ".p12", ".pfx", ".crt"}
FIXED_TIMESTAMP = (1980, 1, 1, 0, 0, 0)


@dataclass
class ArchiveResult:
    archive_path: str
    sha256_path: str
    sha256: str
    file_count: int
    verified: bool


class ArchiveBuilder:
    def build_and_verify(self, source_root: Path, output_zip: Path) -> ArchiveResult:
        root = source_root.resolve()
        requested_zip = Path(output_zip)
        if requested_zip.is_symlink():
            raise ValueError(f"Archive output must not be a symlink: {requested_zip}")
        zip_path = requested_zip.resolve()
        if zip_path.is_relative_to(root) and (
            not zip_path.relative_to(root).parts or zip_path.relative_to(root).parts[0] != "artifacts"
        ):
            raise ValueError("Archive output inside the source workspace must be under artifacts/.")
        sha_path = Path(f"{zip_path}.sha256")
        if sha_path.is_symlink():
            raise ValueError(f"Checksum output must not be a symlink: {sha_path}")
        zip_path.parent.mkdir(parents=True, exist_ok=True)

        files_added = 0
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            for path in sorted(root.rglob("*")):
                if path.is_symlink() or not path.is_file():
                    continue
                resolved = path.resolve()
                if not resolved.is_relative_to(root) or resolved == zip_path:
                    continue
                relative_path = path.relative_to(root)
                if any(
                    part in EXCLUDED_PARTS or part.endswith(".egg-info")
                    for part in relative_path.parts
                ):
                    continue
                name = path.name.lower()
                if name == ".env" or name.startswith(".env."):
                    continue
                if path.suffix.lower() in EXCLUDED_SUFFIXES or name.endswith(".sha256"):
                    continue
                arcname = str(PurePosixPath("autonomous_builder", *relative_path.parts))
                info = zipfile.ZipInfo(arcname, date_time=FIXED_TIMESTAMP)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                zf.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
                files_added += 1

        digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
        sha_path.write_text(f"{digest}  {zip_path.name}\n", encoding="utf-8")
        return ArchiveResult(str(zip_path), str(sha_path), digest, files_added, self.verify_archive(zip_path, digest))

    def verify_archive(self, zip_path: Path, expected_sha256: str | None = None) -> bool:
        if not zip_path.exists():
            return False
        with zipfile.ZipFile(zip_path, "r") as zf:
            if zf.testzip() is not None:
                return False
        if expected_sha256 is not None:
            return hashlib.sha256(zip_path.read_bytes()).hexdigest() == expected_sha256
        return True
