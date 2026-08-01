from pathlib import Path

import pytest

from pharos_technikon.application.planner import ApplicationPlanner
from pharos_technikon.application.transaction import ApplicationTransaction
from pharos_technikon.errors import StalePlanError


def test_stale_plan_refuses_write(registry, tmp_path: Path) -> None:
    target = tmp_path / "module.py"
    target.write_text("", encoding="utf-8")
    plan = ApplicationPlanner(registry).plan(
        "numpy.require_finite",
        target=target,
        workspace=tmp_path,
        supplied_parameters={"function_name": "require_finite"},
    )
    target.write_text("# changed after planning\n", encoding="utf-8")
    with pytest.raises(StalePlanError):
        ApplicationTransaction().execute(plan)
