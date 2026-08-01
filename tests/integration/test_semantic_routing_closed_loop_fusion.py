from __future__ import annotations

import json
import uuid
from pathlib import Path

from pharos_procedural_memory.cli import main as ppm_cli_main
from pharos_technikon.cli import main as technikon_cli_main


def test_cli_language_inspect_and_resolve(tmp_path: Path, capsys) -> None:
    workspace = tmp_path / "ts_project"
    workspace.mkdir()
    (workspace / "package.json").write_text('{"name": "test", "type": "module"}', encoding="utf-8")
    (workspace / "index.ts").write_text("console.log('ts');", encoding="utf-8")

    # 1. technikon language inspect
    ret = technikon_cli_main(["language", "inspect", str(workspace)])
    assert ret == 0
    captured = capsys.readouterr().out
    data = json.loads(captured)
    assert "entries" in data

    # 2. technikon language resolve
    ret = technikon_cli_main(
        ["language", "resolve", "--workspace", str(workspace), "--target", "index.ts"]
    )
    assert ret == 0
    captured = capsys.readouterr().out
    res_data = json.loads(captured)
    assert res_data["certainty"] == "EXACT"
    assert res_data["selected_languages"] == ["TypeScript"]

    # 3. ppm language resolve (legacy dual identity check)
    ret_ppm = ppm_cli_main(
        ["language", "resolve", "--workspace", str(workspace), "--target", "index.ts"]
    )
    assert ret_ppm == 0


def test_cli_attempt_full_lifecycle(tmp_path: Path, capsys) -> None:
    workspace = tmp_path / "ws"
    workspace.mkdir()
    (workspace / "app.py").write_text("print('hello')", encoding="utf-8")

    task_id = f"fusion-{uuid.uuid4().hex[:8]}"
    praxis_file = tmp_path / "praxis.json"
    praxis_file.write_text(
        json.dumps(
            {
                "task_id": task_id,
                "intent": "verify_app",
                "workspace": str(workspace),
                "target_files": ["app.py"],
                "budget": "B1",
            }
        ),
        encoding="utf-8",
    )

    # start
    ret = technikon_cli_main(["attempt", "start", str(praxis_file)])
    assert ret == 0
    captured = capsys.readouterr().out
    snap = json.loads(captured)
    att_id = snap["attempt_id"]
    assert snap["current_state"] == "NEW"

    # step
    ret = technikon_cli_main(["attempt", "step", att_id])
    assert ret == 0
    captured = capsys.readouterr().out
    snap_step = json.loads(captured)
    assert snap_step["current_state"] == "PROFILED"

    # show
    ret = technikon_cli_main(["attempt", "show", att_id])
    assert ret == 0

    # replay
    ret = technikon_cli_main(["attempt", "replay", att_id])
    assert ret == 0
    _ = capsys.readouterr()

    # trace
    ret = technikon_cli_main(["attempt", "trace", att_id])
    assert ret == 0
    captured = capsys.readouterr().out
    events = json.loads(captured)
    assert len(events) >= 2


def test_cli_aporia_ingest_explain_gc(tmp_path: Path, capsys) -> None:
    event_file = tmp_path / "event.json"
    event_file.write_text(
        json.dumps({"event_type": "TEST_FAILURE", "payload": {"code": 1, "msg": "failed"}}),
        encoding="utf-8",
    )

    ret = technikon_cli_main(["aporia", "ingest", str(event_file)])
    assert ret == 0
    _ = capsys.readouterr()

    ret = technikon_cli_main(["aporia", "gc", "--dry-run"])
    assert ret == 0
    captured = capsys.readouterr().out
    gc_data = json.loads(captured)
    assert "target_budget_bytes" in gc_data
