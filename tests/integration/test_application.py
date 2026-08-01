from __future__ import annotations

from pathlib import Path

from pharos_technikon.application.planner import ApplicationPlanner
from pharos_technikon.application.transaction import ApplicationTransaction
from pharos_technikon.enums import ApplyStatus


def test_plan_dry_run_apply_and_idempotence(registry, tmp_path: Path) -> None:
    target = tmp_path / "module.py"
    target.write_text('"""Example."""\n\nfrom __future__ import annotations\n', encoding="utf-8")
    planner = ApplicationPlanner(registry)
    plan = planner.plan(
        "numpy.normalize_axis",
        target=target,
        workspace=tmp_path,
        supplied_parameters={"function_name": "normalize_rows", "default_axis": 1},
    )
    transaction = ApplicationTransaction()
    preview = transaction.execute(plan, dry_run=True)
    assert preview.status is ApplyStatus.DRY_RUN
    assert "def normalize_rows" in preview.diff
    assert "def normalize_rows" not in target.read_text(encoding="utf-8")

    result = transaction.execute(plan)
    assert result.status is ApplyStatus.VERIFIED
    updated = target.read_text(encoding="utf-8")
    assert updated.count("import numpy as np") == 1
    assert updated.count("def normalize_rows") == 1

    second_plan = planner.plan(
        "numpy.normalize_axis",
        target=target,
        workspace=tmp_path,
        supplied_parameters={"function_name": "normalize_rows", "default_axis": 1},
    )
    second = transaction.execute(second_plan)
    assert second.status is ApplyStatus.NO_CHANGE
