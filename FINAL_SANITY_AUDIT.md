# Release sanity audit

The canonical source is the snapshot described in `COMPLETION_AUDIT.md`.
The legacy `engine` test is quarantined and is not included in the release.
The source metadata and license identify version 0.1.0 under MIT; no Git commit,
publication, automated secret scan, or coordinated review is claimed.

Run `python3 -m pytest -q tests` with pytest installed, check the ZIP and its
SHA-256 checksum, and rerun the available suite after extracting the archive.
Filename filtering is not secret scanning or protection against concurrent
filesystem changes.
