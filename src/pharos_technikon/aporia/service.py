from __future__ import annotations

from pathlib import Path

from .artifacts import ArtifactStore
from .compiler import AporiaCompiler
from .enums import ErrorClassification, ErrorSeverity
from .fingerprint import compute_error_fingerprint
from .index import AporiaIndex
from .journal import EventJournal
from .models import (
    CommandEvent,
    ErrorProfile,
)
from .promotion import TrustManager
from .retrieval import AporiaRetrieval
from .runner import CommandRunner


class AporiaService:
    def __init__(self, state_dir: Path | str) -> None:
        self.state_dir = Path(state_dir).expanduser().resolve()
        self.aporia_dir = self.state_dir / "aporia"
        self.aporia_dir.mkdir(parents=True, exist_ok=True)

        self.journal = EventJournal(self.aporia_dir)
        self.index = AporiaIndex(self.aporia_dir / "indexes" / "aporia.sqlite")
        self.artifact_store = ArtifactStore(self.aporia_dir)
        self.compiler = AporiaCompiler(self.journal, self.index)
        self.retrieval = AporiaRetrieval(self.index)
        self.trust_manager = TrustManager(self.journal, self.index)

    def capture_command(
        self,
        workspace: Path | str,
        command_argv: tuple[str, ...] | list[str],
        tool_family: str = "generic",
    ) -> CommandEvent:
        runner = CommandRunner(workspace, self.artifact_store)
        event = runner.run(command_argv, tool_family=tool_family)
        self.journal.append("COMMAND_EVENT", event.model_dump())
        self.index.insert_command_event(event)

        # If failed, capture error observation
        if event.exit_code != 0:
            stderr_text = (
                self.artifact_store.read_text(event.stderr_artifact)
                if event.stderr_artifact
                else ""
            )
            fp = compute_error_fingerprint(
                tool_family=tool_family,
                phase="execution",
                exception_type="CommandError" if event.exit_code != 124 else "TimeoutError",
                diagnostic_text=stderr_text or f"Command failed with exit code {event.exit_code}",
                workspace=str(workspace),
            )
            err_profile = ErrorProfile(
                error_id=f"err-{fp.fingerprint_sha256[:12]}",
                fingerprint=fp,
                classification=ErrorClassification.RUNTIME,
                severity=ErrorSeverity.HIGH if event.exit_code != 0 else ErrorSeverity.LOW,
                first_observed_at=event.timestamp_utc,
                last_observed_at=event.timestamp_utc,
            )
            self.journal.append("ERROR_PROFILE", err_profile.model_dump())
            self.index.insert_error_profile(err_profile)

        return event

    def rebuild_index(self) -> int:
        return self.compiler.rebuild()
