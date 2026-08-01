# Pharos Technikon — Aporia Security & Privacy Policy

## Core Security Requirements

### 1. Fail-Closed Secret Redaction
Before any command output, log line, error message, or environment structure is appended to the event journal or indexed in SQLite, it passes through `redact_structure()` / `redact_text()`.

#### Redacted Token Categories:
- **GitHub Tokens**: `ghp_...`, `github_pat_...` -> `<SECRET:GITHUB_TOKEN>`
- **API Keys**: `sk-...`, `sk-ant-...`, `AIzaSy...` -> `<SECRET:API_KEY>`
- **Bearer Tokens**: `Bearer ...` -> `Bearer <SECRET:BEARER_TOKEN>`
- **Passwords & Credentials**: `://user:pass@...` -> `://user:<SECRET:PASSWORD>@`
- **Cookies**: `Cookie: ...` -> `<SECRET:COOKIE>`
- **PEM Private Keys**: `-----BEGIN PRIVATE KEY-----` -> `<SECRET:PEM_PRIVATE_KEY>`
- **Environment Assignments**: `KEY_SECRET=val`, `API_KEY=val`, `TOKEN=val` -> `KEY=<SECRET:ENV_VAR>`
- **Personal Identifiers**: Email addresses (`<EMAIL>`), Home paths (`<HOME>`), Temp paths (`<TEMP_PATH>`), UUIDs (`<UUID>`), PIDs (`PID <PID>`), Memory addresses (`<MEMORY_ADDRESS>`).

### 2. Path Traversal & Shell Metacharacter Protection
- All command subprocesses are executed captive via `subprocess.run(argv, shell=False)`. Shell string evaluation and metacharacter execution (`|`, `;`, `&&`, `$()`) are strictly forbidden.
- Workspaces and relative target paths are verified with `resolve_inside(workspace, target)` to prevent directory escape (`../../..`).

### 3. Trust Plane Boundary & Anti-Self-Promotion
- Autonomous self-promotion by subagents or automated execution loops to `TRUSTED` status is strictly rejected by `TrustManager`.
- Promotion to `TRUSTED` requires explicit human operator confirmation (`promoted_by != "technikon.*"` and `promoted_by != "auto"`).
