# Pharos Technikon — Aporia Event Model Specification

## Overview
Every command execution, error observation, resolution profile, negative knowledge record, and evidence crystal is stored as a structured Pydantic frozen model event within the append-only Aporia event journal.

## Event Types

### 1. `COMMAND_EVENT`
Captures captive subprocess execution metrics and artifact references.
```json
{
  "schema_version": "1.0.0",
  "event_id": "evt-b8556a64c39d",
  "timestamp_utc": "2026-08-01T06:00:00+00:00",
  "command_argv": ["pytest"],
  "tool_family": "pytest",
  "workspace": "<WORKSPACE>",
  "cwd_relative": ".",
  "repository_profile_sha256": "3aef...",
  "environment_fingerprint": "552afb0b6077",
  "exit_code": 1,
  "signal": null,
  "duration_ms": 450.2,
  "stdout_artifact": {"sha256": "..."},
  "stderr_artifact": {"sha256": "..."},
  "diagnostic_slices": [],
  "hardware_cost": {"wall_time_ms": 450.2, "stdout_bytes": 120, "stderr_bytes": 45},
  "invoked_by": "technikon.runner",
  "provenance": {}
}
```

### 2. `ERROR_PROFILE`
Describes observed error signatures and their initial classification.
- `error_id`: `err-<hash[:12]>`
- `fingerprint`: `ErrorFingerprint` (SHA-256 canonical hash)
- `classification`: `SYNTAX | TYPE_CHECK | LINT | DEPENDENCY | RUNTIME | VERIFICATION | TIMEOUT | UNKNOWN`
- `severity`: `LOW | MEDIUM | HIGH | CRITICAL`
- `evidence_level`: `OBSERVATION | CANDIDATE | TRUSTED | QUARANTINED | ARCHIVED`

### 3. `INTERVENTION_RECORD`
Action attempted to resolve an observed error.
- `intervention_id`: `int-<hash[:12]>`
- `kind`: `PARAM_CHANGE | IMPORT_ADD | ENV_FIX | DEPENDENCY_INSTALL | RECIPE_SWITCH | CODE_EDIT | ABSTAIN`

### 4. `OUTCOME_RECORD`
Verification result following an intervention.
- `outcome_id`: `out-<hash[:12]>`
- `status`: `SUCCESS | PARTIAL_SUCCESS | FAILURE | CONTRADICTED | STALE`

### 5. `NEGATIVE_KNOWLEDGE`
Records failed interventions to prevent repeating known invalid repair paths.

### 6. `EVIDENCE_CRYSTAL`
Distilled context bundle for bounded intelligence tasks under strict token/byte constraints.
