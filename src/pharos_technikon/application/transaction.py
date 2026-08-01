from __future__ import annotations

import difflib
import os
import tempfile
from pathlib import Path

from ..enums import ApplyStatus, VerificationStatus
from ..errors import StalePlanError
from ..hashing import sha256_file
from ..models import ApplicationPlan, VerificationReport
from ..paths import resolve_inside
from ..verification.gate import verify_python_source
from .python_ast import PythonAstEditor


class ApplicationTransaction:
    def __init__(self) -> None:
        self.editor = PythonAstEditor()

    def execute(self, plan: ApplicationPlan, *, dry_run: bool = False) -> VerificationReport:
        workspace = Path(plan.workspace)
        target = resolve_inside(workspace, plan.target_path)
        original = target.read_text(encoding="utf-8") if target.exists() else ""
        actual_hash = sha256_file(target) if target.exists() else None
        if actual_hash != plan.target_file_sha256_before:
            raise StalePlanError("target changed after planning; refusing to apply stale plan")

        if plan.profile_sha256 is not None:
            from ..repository.profiler import RepositoryProfiler

            current_profile = RepositoryProfiler(workspace).profile()
            if current_profile.profile_sha256 != plan.profile_sha256:
                msg = "repository profile hash changed; refusing to apply stale plan"
                raise StalePlanError(msg)

        if plan.operation == "insert_module_members":
            edit = self.editor.insert_module_members(
                original,
                plan.rendered_payload,
                plan.required_imports,
            )
        else:
            if target.exists():
                raise StalePlanError("create_file operation cannot overwrite an existing file")
            from .editor import EditResult
            edit = EditResult(
                source=plan.rendered_payload,
                changed=True,
                symbols=plan.expected_symbols,
            )

        diff = "".join(
            difflib.unified_diff(
                original.splitlines(keepends=True),
                edit.source.splitlines(keepends=True),
                fromfile=str(target),
                tofile=str(target),
            )
        )
        record = verify_python_source(edit.source)
        if record.status is not VerificationStatus.PASS:
            return VerificationReport(
                status=ApplyStatus.VALIDATION_FAILED,
                records=(record,),
                target_path=str(target),
                changed=False,
                diff=diff,
            )
        if not edit.changed:
            return VerificationReport(
                status=ApplyStatus.NO_CHANGE,
                records=(record,),
                target_path=str(target),
                changed=False,
                diff="",
                target_sha256_after=actual_hash,
            )
        if dry_run:
            return VerificationReport(
                status=ApplyStatus.DRY_RUN,
                records=(record,),
                target_path=str(target),
                changed=True,
                diff=diff,
            )

        target.parent.mkdir(parents=True, exist_ok=True)
        file_descriptor, temporary_name = tempfile.mkstemp(
            prefix=f".{target.name}.", suffix=".technikon-tmp", dir=target.parent
        )
        try:
            with os.fdopen(file_descriptor, "w", encoding="utf-8", newline="") as handle:
                handle.write(edit.source)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary_name, target)
        finally:
            temporary = Path(temporary_name)
            if temporary.exists():
                temporary.unlink()
        after_hash = sha256_file(target)
        return VerificationReport(
            status=ApplyStatus.VERIFIED,
            records=(record,),
            target_path=str(target),
            changed=True,
            diff=diff,
            target_sha256_after=after_hash,
        )
