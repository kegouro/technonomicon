from __future__ import annotations

from pathlib import Path

from pharos_technikon.aporia import (
    ContextualMemorySpec,
    MemoryLifecycleState,
    PackagingAdapter,
    RedactionVerdict,
    evaluate_context_compatibility,
    evaluate_memory_retention,
    evaluate_redaction,
    plan_garbage_collection,
)
from pharos_technikon.lattice import (
    AttemptEngine,
    AttemptState,
    BudgetTier,
    PraxisIR,
    is_valid_transition,
)
from pharos_technikon.repository.languages import (
    LanguageCertainty,
    LanguageDetector,
    TaskLanguageResolution,
)


def test_language_detection_precedence(tmp_path: Path) -> None:
    # 1. Pure Python workspace
    py_dir = tmp_path / "py_workspace"
    py_dir.mkdir()
    (py_dir / "pyproject.toml").write_text("[project]\nname='test'\n", encoding="utf-8")
    (py_dir / "main.py").write_text("print('hello')", encoding="utf-8")

    detector = LanguageDetector(py_dir)
    inv = detector.build_inventory()
    assert inv.dominant_language == "Python"
    assert len(inv.entries) > 0

    res = detector.resolve_task_language(target_path=py_dir / "main.py")
    assert res.certainty == LanguageCertainty.EXACT
    assert res.selected_languages == ("Python",)

    # 2. Shebang without extension
    sh_file = py_dir / "script_runner"
    sh_file.write_text("#!/bin/bash\necho 'running'\n", encoding="utf-8")
    sh_res = detector.resolve_task_language(target_path=sh_file)
    assert sh_res.certainty == LanguageCertainty.STRONG
    assert sh_res.selected_languages == ("Bash",)

    # 3. Explicit task language override
    exp_res = detector.resolve_task_language(explicit_language="Rust")
    assert exp_res.certainty == LanguageCertainty.EXPLICIT
    assert exp_res.selected_languages == ("Rust",)


def test_bash_vs_posix_sh(tmp_path: Path) -> None:
    posix_path = tmp_path / "posix.sh"
    posix_path.write_text("#!/bin/sh\necho foo\n", encoding="utf-8")

    bash_path = tmp_path / "bash.sh"
    bash_path.write_text("#!/bin/bash\nfunction bar() { [[ 1 -eq 1 ]]; }\n", encoding="utf-8")

    detector = LanguageDetector(tmp_path)
    res_posix = detector.resolve_task_language(target_path=posix_path)
    res_bash = detector.resolve_task_language(target_path=bash_path)

    assert res_posix.selected_languages == ("POSIX sh",)
    assert res_bash.selected_languages == ("Bash",)


def test_packaging_adapter_parsing() -> None:
    adapter = PackagingAdapter()

    log1 = "ERROR: No matching distribution found for numpy==9.9.9"
    res1 = adapter.parse(log1)
    assert "no_matching_distribution" in res1.diagnostic_codes

    log2 = "ModuleNotFoundError: No module named build"
    res2 = adapter.parse(log2)
    assert "missing_build_backend" in res2.diagnostic_codes

    log3 = "ValueError: Invalid pyproject.toml table format"
    res3 = adapter.parse(log3)
    assert "invalid_pyproject" in res3.diagnostic_codes


def test_redaction_verdict() -> None:
    safe_text = "def hello(): pass"
    verdict1, text1 = evaluate_redaction(safe_text)
    assert verdict1 == RedactionVerdict.SAFE_TO_PERSIST
    assert text1 == safe_text

    priv_key = "-----BEGIN RSA PRIVATE KEY-----\nMIIEogIBAAKCAQEA..."
    verdict2, text2 = evaluate_redaction(priv_key)
    assert verdict2 == RedactionVerdict.METADATA_ONLY
    assert "<METADATA_ONLY" in text2

    binary_nul = "hello\x00world"
    verdict3, text3 = evaluate_redaction(binary_nul)
    assert verdict3 == RedactionVerdict.REJECTED
    assert "<REJECTED" in text3


def test_state_machine_transitions() -> None:
    # Valid transitions
    assert is_valid_transition(None, AttemptState.NEW)
    assert is_valid_transition(AttemptState.NEW, AttemptState.PROFILED)
    assert is_valid_transition(AttemptState.PROFILED, AttemptState.LANGUAGE_RESOLVED)
    assert is_valid_transition(AttemptState.LANGUAGE_RESOLVED, AttemptState.PREFLIGHTED)
    assert is_valid_transition(AttemptState.PLANNED, AttemptState.DRY_RUN)
    assert is_valid_transition(AttemptState.VERIFYING, AttemptState.VERIFIED)

    # Illegal transitions
    assert not is_valid_transition(AttemptState.NEW, AttemptState.VERIFIED)
    assert not is_valid_transition(AttemptState.FAILED, AttemptState.VERIFIED)
    assert not is_valid_transition(AttemptState.ABSTAINED, AttemptState.PLANNED)


def test_attempt_engine_closed_loop(tmp_path: Path) -> None:
    state_dir = tmp_path / ".technikon"
    workspace = tmp_path / "ws"
    workspace.mkdir()
    (workspace / "test.py").write_text("print('ok')", encoding="utf-8")

    praxis = PraxisIR(
        task_id="task-100",
        intent="run_tests",
        workspace=str(workspace),
        target_files=["test.py"],
        budget=BudgetTier.B1,
    )

    engine = AttemptEngine(state_dir)
    snap0 = engine.start(praxis)
    assert snap0.current_state == AttemptState.NEW
    assert snap0.step_count == 0

    # Advance through state machine
    snap1 = engine.advance("att-task-100")
    assert snap1.current_state == AttemptState.PROFILED

    snap2 = engine.advance("att-task-100")
    assert snap2.current_state == AttemptState.LANGUAGE_RESOLVED

    # Deterministic replay check
    replay_snap = engine.replay("att-task-100")
    assert replay_snap.current_state == snap2.current_state
    assert replay_snap.snapshot_sha256 == snap2.snapshot_sha256


def test_unsupported_language_application_fail(tmp_path: Path) -> None:
    state_dir = tmp_path / ".technikon"
    workspace = tmp_path / "ws_multi"
    workspace.mkdir()
    (workspace / "main.rs").write_text("fn main() {}", encoding="utf-8")
    (workspace / "app.ts").write_text("console.log()", encoding="utf-8")
    (workspace / "module.py").write_text("x = 1", encoding="utf-8")
    (workspace / "module.pyi").write_text("x: int", encoding="utf-8")

    # 1. Single Rust target -> rejected
    praxis_rust = PraxisIR(
        task_id="t-rust", intent="test", workspace=str(workspace), target_files=["main.rs"]
    )
    e1 = AttemptEngine(state_dir / "1")
    e1.start(praxis_rust)
    e1.advance("att-t-rust")
    e1.advance("att-t-rust")
    s1 = e1.advance("att-t-rust")
    assert s1.current_state == AttemptState.FAILED
    assert "main.rs" in s1.evidence_ids

    # 2. Single TypeScript target -> rejected
    praxis_ts = PraxisIR(
        task_id="t-ts", intent="test", workspace=str(workspace), target_files=["app.ts"]
    )
    e2 = AttemptEngine(state_dir / "2")
    e2.start(praxis_ts)
    e2.advance("att-t-ts")
    e2.advance("att-t-ts")
    s2 = e2.advance("att-t-ts")
    assert s2.current_state == AttemptState.FAILED
    assert "app.ts" in s2.evidence_ids

    # 3. Python + TypeScript targets -> rejected (mixed unsupported)
    praxis_mix = PraxisIR(
        task_id="t-mix",
        intent="test",
        workspace=str(workspace),
        target_files=["module.py", "app.ts"],
    )
    e3 = AttemptEngine(state_dir / "3")
    e3.start(praxis_mix)
    e3.advance("att-t-mix")
    e3.advance("att-t-mix")
    s3 = e3.advance("att-t-mix")
    assert s3.current_state == AttemptState.FAILED
    assert "app.ts" in s3.evidence_ids

    # 4. Python + Pyi targets -> accepted (proceeds to PREFLIGHTED)
    praxis_py = PraxisIR(
        task_id="t-py",
        intent="test",
        workspace=str(workspace),
        target_files=["module.py", "module.pyi"],
    )
    e4 = AttemptEngine(state_dir / "4")
    e4.start(praxis_py)
    e4.advance("att-t-py")
    e4.advance("att-t-py")
    s4 = e4.advance("att-t-py")
    assert s4.current_state in (AttemptState.PREFLIGHTED, AttemptState.FAILED)
    # verify not failed for unsupported language
    events4 = e4._read_events("att-t-py")
    assert not any(e.reason_code == "LANGUAGE_APPLICATION_UNSUPPORTED" for e in events4)

    # 5. No target files -> no false rejection
    praxis_none = PraxisIR(
        task_id="t-none", intent="test", workspace=str(workspace), target_files=[]
    )
    e5 = AttemptEngine(state_dir / "5")
    e5.start(praxis_none)
    e5.advance("att-t-none")
    e5.advance("att-t-none")
    e5.advance("att-t-none")
    events5 = e5._read_events("att-t-none")
    assert not any(e.reason_code == "LANGUAGE_APPLICATION_UNSUPPORTED" for e in events5)


def test_contextual_memory_retention_and_gc() -> None:
    spec = ContextualMemorySpec(
        language_predicates=("Python",),
        ecosystems=("pip",),
        lifecycle_state=MemoryLifecycleState.ACTIVE,
    )
    lang_res = TaskLanguageResolution(
        selected_languages=("Python",),
        ecosystems=("pip",),
        certainty=LanguageCertainty.EXACT,
    )

    score, strong = evaluate_context_compatibility(spec, lang_res)
    assert score >= 0.8
    assert strong is True

    util, net_val = evaluate_memory_retention("error-001", successes=9, trials=10, size_bytes=2048)
    assert util > 0.5
    assert net_val > 0.0

    records = [{"error_id": f"err-{i}", "status": "ACTIVE"} for i in range(10)]
    report = plan_garbage_collection(records, target_budget_bytes=100)
    assert report.exceeds_budget is True
    assert len(report.proposals) > 0
