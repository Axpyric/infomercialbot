from pathlib import Path
from zipfile import ZipFile

from autonomous_builder.packaging.archive_builder import ArchiveBuilder


def test_archive_builder_creates_and_verifies_zip(tmp_path: Path) -> None:
    src = tmp_path / "src"
    src.mkdir()
    (src / "README.md").write_text("hello", encoding="utf-8")
    out_zip = tmp_path / "artifacts" / "pkg.zip"

    res = ArchiveBuilder().build_and_verify(src, out_zip)
    assert res.verified is True
    assert Path(res.archive_path).exists()
    assert Path(res.sha256_path).exists()
    assert len(res.sha256) == 64


def test_archive_omits_runtime_artifacts_and_logs(tmp_path: Path) -> None:
    src = tmp_path / "src"
    (src / "artifacts").mkdir(parents=True)
    (src / "logs").mkdir()
    (src / "README.md").write_text("hello", encoding="utf-8")
    (src / "artifacts" / "build_report.json").write_text("{}", encoding="utf-8")
    (src / "logs" / "state.json").write_text("{}", encoding="utf-8")

    result = ArchiveBuilder().build_and_verify(src, tmp_path / "dist" / "pkg.zip")

    with ZipFile(result.archive_path) as archive:
        names = archive.namelist()
    assert names == ["autonomous_builder/README.md"]


def test_archive_omits_dotenv_and_key_material(tmp_path: Path) -> None:
    src = tmp_path / "src"
    src.mkdir()
    nested = src / "config"
    nested.mkdir()
    for name in (".env", ".env.local", ".env.production", ".env.example",
                 "file.env", "server.pem", "private.KEY", "client.p12", "client.pfx", "server.CRT"):
        (nested / name).write_text("private", encoding="utf-8")
    (nested / "settings.json").write_text("{}", encoding="utf-8")

    result = ArchiveBuilder().build_and_verify(src, tmp_path / "pkg.zip")

    with ZipFile(result.archive_path) as archive:
        assert archive.namelist() == ["autonomous_builder/config/settings.json"]


def test_archive_omits_symlinks_to_inside_and_outside_workspace(tmp_path: Path) -> None:
    src = tmp_path / "src"
    src.mkdir()
    (src / "safe.txt").write_text("safe", encoding="utf-8")
    outside = tmp_path / "outside.txt"
    outside.write_text("outside", encoding="utf-8")
    (src / "external-link.txt").symlink_to(outside)
    (src / "internal-link.txt").symlink_to(src / "safe.txt")
    (src / "directory-link").symlink_to(tmp_path, target_is_directory=True)

    result = ArchiveBuilder().build_and_verify(src, tmp_path / "pkg.zip")

    with ZipFile(result.archive_path) as archive:
        assert archive.namelist() == ["autonomous_builder/safe.txt"]
