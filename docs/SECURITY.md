# Security

Permission checks depend on the caller supplying the correct operation type.
Executable names are resolved to absolute paths when a `CommandRunner` is
created, and path-qualified command names are rejected. This does not prevent
an unsafe executable from being selected through a compromised `PATH`.
The executable allowlist and argument-array subprocesses are not a sandbox:
allowed programs can execute arbitrary code or access the network. Test
execution also runs project code. Use only trusted workspaces or a separately
isolated environment. Audit logging is optional and does not cover every change.
Build validation parses required module sources without importing them; it does
not prove runtime imports or dependency availability.
Project tests are not run unless the caller explicitly opts in with
`--allow-project-code` (or the corresponding Python API argument). That opt-in
is approval to execute code, not an isolation boundary.
Command audit logs omit argument values. Captured test output, state, and report
text use heuristic redaction for common secret assignments and token formats;
this is not a secret scanner and cannot guarantee arbitrary credentials are
removed.

Archives exclude symlinks, `.env` files and variants, common key and certificate
extensions (`.pem`, `.key`, `.p12`, `.pfx`, `.crt`), and runtime `artifacts`
and `logs` directories. This is not a
secret scanner: review archive contents before sharing. Build from a trusted,
stable workspace; path checks do not isolate concurrent filesystem changes.
