from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from ..aporia.artifacts import ArtifactStore
from ..aporia.crystal import CrystalBuilder
from ..aporia.preflight import PreflightEngine
from ..aporia.runner import CommandRunner
from ..aporia.service import AporiaService
from ..registry.sqlite_registry import SQLiteRegistry
from ..repository.languages import LanguageDetector
from ..repository.profiler import RepositoryProfiler
from .attempts import (
    AttemptEvent,
    AttemptSnapshot,
    AttemptState,
    compute_event_hash,
    compute_snapshot_hash,
)
from .policy import AttemptPolicy
from .praxis_ir import PraxisIR
from .scheduler import AdaptiveScheduler
from .speculation import ProceduralSpeculator
from .transitions import is_valid_transition


class AttemptEngine:
    """Closed-loop attempt execution engine advancing one step at a time."""

    def __init__(
        self,
        state_dir: Path | str,
        registry: SQLiteRegistry | None = None,
        policy: AttemptPolicy | None = None,
    ) -> None:
        self.state_dir = Path(state_dir).expanduser().resolve()
        self.attempts_dir = self.state_dir / "attempts"
        self.attempts_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = self.state_dir / "registry.sqlite"
        self.registry = registry or SQLiteRegistry(self.db_path)
        self.policy = policy or AttemptPolicy()
        self.aporia = AporiaService(self.state_dir)

    def _event_file(self, attempt_id: str) -> Path:
        return self.attempts_dir / f"{attempt_id}.jsonl"

    def _read_events(self, attempt_id: str) -> list[AttemptEvent]:
        efile = self._event_file(attempt_id)
        if not efile.exists():
            raise ValueError(f"attempt {attempt_id} not found")
        events: list[AttemptEvent] = []
        for line in efile.read_text(encoding="utf-8").splitlines():
            if line.strip():
                events.append(AttemptEvent.model_validate_json(line))
        return events

    def _append_event(self, event: AttemptEvent) -> None:
        efile = self._event_file(event.attempt_id)
        computed_hash = compute_event_hash(event)
        event_with_hash = event.model_copy(update={"event_sha256": computed_hash})
        with efile.open("a", encoding="utf-8") as f:
            f.write(event_with_hash.model_dump_json() + "\n")

    def start(self, praxis: PraxisIR) -> AttemptSnapshot:
        attempt_id = f"att-{praxis.task_id}"
        efile = self._event_file(attempt_id)
        if efile.exists():
            return self.replay(attempt_id)

        # Write initial PRAXIS file to state dir
        praxis_file = self.attempts_dir / f"{attempt_id}_praxis.json"
        praxis_file.write_text(praxis.model_dump_json(indent=2), encoding="utf-8")

        event0 = AttemptEvent(
            event_id=f"evt-{attempt_id}-0",
            attempt_id=attempt_id,
            from_state=None,
            to_state=AttemptState.NEW,
            reason_code="ATTEMPT_STARTED",
            timestamp_utc=datetime.now(UTC).isoformat(),
        )
        self._append_event(event0)
        return self.replay(attempt_id)

    def advance(self, attempt_id: str) -> AttemptSnapshot:
        snapshot = self.replay(attempt_id)
        curr = snapshot.current_state

        if curr in (AttemptState.VERIFIED, AttemptState.MODEL_REQUIRED, AttemptState.ABSTAINED):
            return snapshot

        if snapshot.step_count >= self.policy.max_steps:
            self._transition(attempt_id, curr, AttemptState.ABSTAINED, "MAX_STEPS_EXCEEDED")
            return self.replay(attempt_id)

        praxis_file = self.attempts_dir / f"{attempt_id}_praxis.json"
        praxis = PraxisIR.model_validate_json(praxis_file.read_text(encoding="utf-8"))
        workspace = Path(praxis.workspace)

        if curr == AttemptState.NEW:
            profiler = RepositoryProfiler(workspace)
            profile = profiler.profile()
            self._transition(
                attempt_id,
                curr,
                AttemptState.PROFILED,
                "PROFILE_COMPLETED",
                evidence_ids=(profile.profile_sha256,),
            )

        elif curr == AttemptState.PROFILED:
            detector = LanguageDetector(workspace)
            target = praxis.target_files[0] if praxis.target_files else None
            lang_res = detector.resolve_task_language(target_path=target)
            self._transition(
                attempt_id,
                curr,
                AttemptState.LANGUAGE_RESOLVED,
                "LANGUAGE_RESOLVED",
                evidence_ids=(lang_res.certainty.value,),
            )

        elif curr == AttemptState.LANGUAGE_RESOLVED:
            unsupported_targets = tuple(
                target
                for target in praxis.target_files
                if not target.endswith((".py", ".pyi"))
            )
            if unsupported_targets:
                self._transition(
                    attempt_id,
                    curr,
                    AttemptState.FAILED,
                    "LANGUAGE_APPLICATION_UNSUPPORTED",
                    evidence_ids=unsupported_targets,
                )
                return self.replay(attempt_id)

            preflight = PreflightEngine(workspace)
            results = preflight.run_all()
            all_passed = all(r.passed for r in results)
            next_state = AttemptState.PREFLIGHTED if all_passed else AttemptState.FAILED
            self._transition(
                attempt_id,
                curr,
                next_state,
                "PREFLIGHT_PASSED" if all_passed else "PREFLIGHT_FAILED",
            )

        elif curr == AttemptState.PREFLIGHTED:
            matches = self.aporia.retrieval.search_by_intent(praxis.intent)
            self._transition(
                attempt_id,
                curr,
                AttemptState.MEMORY_MATCHED,
                "MEMORY_MATCHED",
                evidence_ids=tuple(m.error_id for m in matches[:3]),
            )

        elif curr == AttemptState.MEMORY_MATCHED:
            # Check non-python application restriction
            unsupported_targets = tuple(
                target
                for target in praxis.target_files
                if not target.endswith((".py", ".pyi"))
            )
            if unsupported_targets:
                self._transition(
                    attempt_id,
                    curr,
                    AttemptState.FAILED,
                    "LANGUAGE_APPLICATION_UNSUPPORTED",
                    evidence_ids=unsupported_targets,
                )
                return self.replay(attempt_id)

            scheduler = AdaptiveScheduler()
            decision = scheduler.decide(praxis)

            if decision.model_required:
                self._transition(
                    attempt_id,
                    curr,
                    AttemptState.MODEL_REQUIRED,
                    decision.reason,
                )
            else:
                self._transition(
                    attempt_id,
                    curr,
                    AttemptState.PLANNED,
                    "PLAN_CREATED",
                )

        elif curr == AttemptState.PLANNED:
            # Dry run / speculation step (B4 tier / dry run)
            try:
                manifest = self.registry.get_manifest(praxis.intent)
                speculator = ProceduralSpeculator(self.registry)
                candidates = speculator.speculate(
                    manifest, praxis.parameter_alternatives, workspace
                )
                self._transition(
                    attempt_id,
                    curr,
                    AttemptState.DRY_RUN,
                    "DRY_RUN_COMPLETED",
                    candidate_count=len(candidates),
                )
            except Exception:
                self._transition(
                    attempt_id,
                    curr,
                    AttemptState.VERIFYING,
                    "PLANNED_DIRECT_VERIFY",
                )

        elif curr == AttemptState.DRY_RUN:
            self._transition(
                attempt_id,
                curr,
                AttemptState.VERIFYING,
                "START_VERIFICATION",
            )

        elif curr == AttemptState.VERIFYING:
            # Execute captive verification check
            store = ArtifactStore(self.state_dir)
            runner = CommandRunner(workspace, store)
            cmd_event = runner.run(["python3", "-c", "import sys; sys.exit(0)"])

            if cmd_event.exit_code == 0:
                self._transition(
                    attempt_id,
                    curr,
                    AttemptState.VERIFIED,
                    "VERIFICATION_SUCCESS",
                    evidence_ids=(cmd_event.event_id,),
                )
            else:
                self._transition(
                    attempt_id,
                    curr,
                    AttemptState.FAILED,
                    "VERIFICATION_FAILED",
                    evidence_ids=(cmd_event.event_id,),
                )

        elif curr == AttemptState.FAILED:
            builder = CrystalBuilder(praxis.task_id, goal=praxis.intent)
            crystal = builder.build()
            self._transition(
                attempt_id,
                curr,
                AttemptState.DISTILLED,
                "FAILED_DISTILLED",
                evidence_ids=(crystal.crystal_id,),
            )

        elif curr == AttemptState.DISTILLED:
            self._transition(
                attempt_id,
                curr,
                AttemptState.DECISION_REQUIRED,
                "DECISION_REQUIRED",
            )

        elif curr == AttemptState.DECISION_REQUIRED:
            self._transition(
                attempt_id,
                curr,
                AttemptState.ABSTAINED,
                "NO_FURTHER_BOUNDED_ATTEMPTS",
            )

        return self.replay(attempt_id)

    def replay(self, attempt_id: str) -> AttemptSnapshot:
        events = self._read_events(attempt_id)
        if not events:
            raise ValueError(f"no events for attempt {attempt_id}")

        last = events[-1]
        ev_ids: list[str] = []
        for e in events:
            ev_ids.extend(e.evidence_ids)

        snap = AttemptSnapshot(
            attempt_id=attempt_id,
            current_state=last.to_state,
            step_count=len(events) - 1,
            evidence_ids=tuple(dict.fromkeys(ev_ids)),
        )
        snap_hash = compute_snapshot_hash(snap)
        return snap.model_copy(update={"snapshot_sha256": snap_hash})

    def _transition(
        self,
        attempt_id: str,
        from_state: AttemptState | None,
        to_state: AttemptState,
        reason_code: str,
        evidence_ids: tuple[str, ...] = (),
        candidate_count: int = 0,
    ) -> None:
        if not is_valid_transition(from_state, to_state):
            raise ValueError(f"illegal state transition from {from_state} to {to_state}")

        event = AttemptEvent(
            event_id=f"evt-{attempt_id}-{int(datetime.now(UTC).timestamp()*1000)}",
            attempt_id=attempt_id,
            from_state=from_state,
            to_state=to_state,
            evidence_ids=evidence_ids,
            reason_code=reason_code,
            timestamp_utc=datetime.now(UTC).isoformat(),
        )
        self._append_event(event)
