# Security

Permission checks depend on the caller supplying the correct operation type.
The executable allowlist and argument-array subprocesses are not a sandbox:
allowed programs can execute arbitrary code or access the network. Test
execution also runs project code. Use only trusted workspaces or a separately
isolated environment. Audit logging is optional and does not cover every change.

Archives exclude symlinks, `.env` files and variants, common key and certificate
extensions (`.pem`, `.key`, `.p12`, `.pfx`, `.crt`), and runtime `artifacts`
and `logs` directories. This is not a
secret scanner: review archive contents before sharing. Build from a trusted,
stable workspace; path checks do not isolate concurrent filesystem changes.
