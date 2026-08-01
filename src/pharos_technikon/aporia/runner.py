from __future__ import annotations

import hashlib
import os
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path

from .artifacts import ArtifactStore
from .models import CommandEvent, HardwareCostSample


class CommandRunner:
    def __init__(self, workspace: Path | str, artifact_store: ArtifactStore) -> None:
        self.workspace = Path(workspace).expanduser().resolve()
        self.artifact_store = artifact_store

    def run(
        self,
        command_argv: tuple[str, ...] | list[str],
        *,
        tool_family: str = "generic",
        cwd_relative: str = ".",
        timeout_seconds: float = 30.0,
        env_vars: dict[str, str] | None = None,
    ) -> CommandEvent:
        argv = tuple(command_argv)
        if not argv:
            raise ValueError("command_argv must not be empty")

        target_cwd = (self.workspace / cwd_relative).resolve()
        if not target_cwd.is_relative_to(self.workspace):
            raise ValueError(f"target cwd {cwd_relative} escapes workspace {self.workspace}")

        start_time = time.monotonic()
        timestamp_utc = datetime.now(UTC).isoformat()

        exec_env: dict[str, str] | None = None
        if env_vars:
            exec_env = dict(os.environ)
            exec_env.update(env_vars)

        try:
            completed = subprocess.run(
                list(argv),
                cwd=target_cwd,
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
                shell=False,
                env=exec_env,
            )
            duration_ms = (time.monotonic() - start_time) * 1000.0
            exit_code = completed.returncode
            stdout_str = completed.stdout or ""
            stderr_str = completed.stderr or ""
            signal = None
        except subprocess.TimeoutExpired as exc:
            duration_ms = (time.monotonic() - start_time) * 1000.0
            exit_code = 124
            stdout_str = exc.stdout or "" if isinstance(exc.stdout, str) else ""
            stderr_str = f"Command timed out after {timeout_seconds} seconds"
            signal = 9

        stdout_artifact = self.artifact_store.store_text(
            stdout_str, media_type="text/plain", redact=True
        )
        stderr_artifact = self.artifact_store.store_text(
            stderr_str, media_type="text/plain", redact=True
        )

        hardware_cost = HardwareCostSample(
            hardware_profile_id="local_system",
            wall_time_ms=duration_ms,
            stdout_bytes=stdout_artifact.size_bytes,
            stderr_bytes=stderr_artifact.size_bytes,
        )

        raw_parts = (
            timestamp_utc,
            " ".join(argv),
            str(exit_code),
            stdout_artifact.sha256,
            stderr_artifact.sha256,
        )
        event_raw = "|".join(raw_parts)
        event_id = f"evt-{hashlib.sha256(event_raw.encode('utf-8')).hexdigest()[:12]}"

        # Environment fingerprinting without full env dump
        env_fp = hashlib.sha256(f"{target_cwd.as_posix()}|{tool_family}".encode()).hexdigest()[:12]

        return CommandEvent(
            schema_version="1.0.0",
            event_id=event_id,
            timestamp_utc=timestamp_utc,
            command_argv=argv,
            tool_family=tool_family,
            workspace=self.workspace.as_posix(),
            cwd_relative=cwd_relative,
            environment_fingerprint=env_fp,
            exit_code=exit_code,
            signal=signal,
            duration_ms=duration_ms,
            stdout_artifact=stdout_artifact,
            stderr_artifact=stderr_artifact,
            hardware_cost=hardware_cost,
        )
