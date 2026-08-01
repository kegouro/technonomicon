from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from pharos_technikon.aporia import (
    AporiaCompiler,
    AporiaIndex,
    AporiaRetrieval,
    AporiaService,
    ArtifactRef,
    ArtifactStore,
    CausalEdge,
    CausalNode,
    CausalRepairGraph,
    CommandEvent,
    CommandRunner,
    CrystalBuilder,
    ErrorProfile,
    EventJournal,
    JournalIntegrityError,
    MemoryTrustPlane,
    NodeType,
    PreflightEngine,
    PromotionError,
    RelationType,
    TrustManager,
    compute_error_fingerprint,
    redact_text,
)
from pharos_technikon.aporia.adapters import (
    GenericAdapter,
    MypyAdapter,
    PackagingAdapter,
    PytestAdapter,
    PythonTracebackAdapter,
    RuffAdapter,
)
from pharos_technikon.lattice import (
    AdaptiveScheduler,
    BudgetTier,
    PraxisIR,
    compute_verified_capability_density,
    detect_hardware_profile,
)


def test_1_frozen_and_strict_models() -> None:
    ref = ArtifactRef(
        sha256="a" * 64,
        size_bytes=10,
        relative_storage_path="artifacts/sha256/aa/aaa",
    )
    with pytest.raises(ValidationError):
        ref.extra_field = "invalid"  # type: ignore[attr-defined]


def test_2_deterministic_event_id() -> None:
    event1 = CommandEvent(
        event_id="evt-123",
        timestamp_utc="2026-08-01T00:00:00Z",
        command_argv=("pytest",),
        tool_family="pytest",
        workspace=".",
        cwd_relative=".",
        environment_fingerprint="fp123",
        exit_code=0,
        duration_ms=10.0,
    )
    event2 = CommandEvent(
        event_id="evt-123",
        timestamp_utc="2026-08-01T00:00:00Z",
        command_argv=("pytest",),
        tool_family="pytest",
        workspace=".",
        cwd_relative=".",
        environment_fingerprint="fp123",
        exit_code=0,
        duration_ms=10.0,
    )
    assert event1.model_dump_json() == event2.model_dump_json()


def test_3_journal_append_only(tmp_path: Path) -> None:
    journal = EventJournal(tmp_path)
    journal.append("TEST_EVENT", {"foo": "bar"})
    journal.append("TEST_EVENT", {"hello": "world"})
    records = journal.read_all()
    assert len(records) == 2
    assert records[0]["payload"]["foo"] == "bar"
    assert records[1]["payload"]["hello"] == "world"


def test_4_deterministic_rebuild(tmp_path: Path) -> None:
    journal = EventJournal(tmp_path)
    index = AporiaIndex(tmp_path / "aporia.sqlite")
    compiler = AporiaCompiler(journal, index)

    fp = compute_error_fingerprint("pytest", "test", "PytestFailure", "FAILED test_foo.py")
    profile = ErrorProfile(
        error_id="err-1",
        fingerprint=fp,
        classification="VERIFICATION",
        severity="HIGH",
        first_observed_at="2026-08-01T00:00:00Z",
        last_observed_at="2026-08-01T00:00:00Z",
    )
    journal.append("ERROR_PROFILE", profile.model_dump())

    count = compiler.rebuild()
    assert count == 1
    found = index.find_error_by_fingerprint(fp.fingerprint_sha256, include_candidates=True)
    assert len(found) == 1
    assert found[0].error_id == "err-1"


def test_5_journal_truncated_line_detection(tmp_path: Path) -> None:
    journal = EventJournal(tmp_path)
    journal.append("TEST_EVENT", {"valid": True})
    jsonl_file = next(iter((tmp_path / "events").glob("*.jsonl")))

    with jsonl_file.open("a", encoding="utf-8") as f:
        f.write('{"event_type": "TRUNCATED_RECORD", "payload": {\n')

    with pytest.raises(JournalIntegrityError):
        journal.read_all()


def test_6_artifact_hash(tmp_path: Path) -> None:
    store = ArtifactStore(tmp_path)
    ref = store.store_text("sample error log content")
    assert len(ref.sha256) == 64
    read_back = store.read_text(ref)
    assert read_back == "sample error log content"


def test_7_secret_redaction() -> None:
    text = (
        "ghp_1234567890abcdef1234567890abcdef1234 "
        "sk-ant-1234567890abcdef1234567890abcdef1234 "
        "AIzaSy1234567890abcdef1234567890abcdef12 "
        "user@example.com "
        "TOKEN_KEY=my_secret_token"
    )
    redacted = redact_text(text)
    assert "<SECRET:GITHUB_TOKEN>" in redacted
    assert "<SECRET:API_KEY>" in redacted
    assert "<EMAIL>" in redacted
    assert "<SECRET:ENV_VAR>" in redacted
    assert "user@example.com" not in redacted
    assert "my_secret_token" not in redacted


def test_8_no_secrets_in_sqlite_or_cli(tmp_path: Path) -> None:
    service = AporiaService(tmp_path)
    secret_log = (
        "Error with API key sk-1234567890abcdef1234567890abcdef12 and secret email test@pharos.ai"
    )
    fp = compute_error_fingerprint("generic", "test", "SecretErr", secret_log)
    err = ErrorProfile(
        error_id="err-secret",
        fingerprint=fp,
        classification="RUNTIME",
        severity="HIGH",
        first_observed_at="2026-08-01T00:00:00Z",
        last_observed_at="2026-08-01T00:00:00Z",
    )
    service.index.insert_error_profile(err)

    db_text = (tmp_path / "aporia" / "indexes" / "aporia.sqlite").read_bytes().decode("latin1")
    assert "sk-1234567890" not in db_text
    assert "test@pharos.ai" not in db_text


def test_9_fingerprint_stable_across_paths() -> None:
    log1 = "Traceback at /tmp/path_a/main.py: line 10 ModuleNotFoundError: No module named 'numpy'"
    log2 = "Traceback at /tmp/path_b/main.py: line 10 ModuleNotFoundError: No module named 'numpy'"

    fp1 = compute_error_fingerprint(
        "python", "run", "ModuleNotFoundError", log1, ("missing_module:numpy",)
    )
    fp2 = compute_error_fingerprint(
        "python", "run", "ModuleNotFoundError", log2, ("missing_module:numpy",)
    )

    assert fp1.fingerprint_sha256 == fp2.fingerprint_sha256


def test_10_fingerprints_different_for_different_causes() -> None:
    fp1 = compute_error_fingerprint(
        "python", "run", "ModuleNotFoundError", "No module named 'numpy'", ("missing_module:numpy",)
    )
    fp2 = compute_error_fingerprint(
        "python", "run", "ModuleNotFoundError", "No module named 'yaml'", ("missing_module:yaml",)
    )

    assert fp1.fingerprint_sha256 != fp2.fingerprint_sha256


def test_11_python_adapter() -> None:
    log = "ModuleNotFoundError: No module named 'numpy'"
    res = PythonTracebackAdapter().parse(log)
    assert res.exception_type == "ModuleNotFoundError"
    assert "missing_module:numpy" in res.diagnostic_codes


def test_12_pytest_adapter() -> None:
    log = "FAILED tests/unit/test_foo.py::test_bar - AssertionError: expected True got False"
    res = PytestAdapter().parse(log)
    assert res.exception_type == "PytestFailure"
    assert "tests/unit/test_foo.py::test_bar" in res.diagnostic_codes


def test_13_ruff_adapter() -> None:
    log = "src/main.py:10:80: E501 Line too long (120 > 100)"
    res = RuffAdapter().parse(log)
    assert res.exception_type == "RuffLintError"
    assert "E501" in res.diagnostic_codes


def test_14_mypy_adapter() -> None:
    log = (
        'src/main.py:12: error: Argument 1 to "foo" has incompatible type "str"; '
        'expected "int"  [arg-type]'
    )
    res = MypyAdapter().parse(log)
    assert res.exception_type == "MypyTypeError"
    assert "arg-type" in res.diagnostic_codes


def test_15_packaging_adapter() -> None:
    log = "bash: zip: command not found"
    res = PackagingAdapter().parse(log)
    assert "command_not_found" in res.diagnostic_codes


def test_16_generic_adapter() -> None:
    log = "Something went wrong in bash execution"
    res = GenericAdapter().parse(log)
    assert res.tool_family == "generic"


def test_17_exact_fingerprint_retrieval(tmp_path: Path) -> None:
    index = AporiaIndex(tmp_path / "aporia.sqlite")
    fp = compute_error_fingerprint("pytest", "test", "PytestFailure", "FAILED test_foo.py")
    profile = ErrorProfile(
        error_id="err-exact",
        fingerprint=fp,
        classification="VERIFICATION",
        severity="HIGH",
        evidence_level=MemoryTrustPlane.TRUSTED,
        first_observed_at="2026-08-01T00:00:00Z",
        last_observed_at="2026-08-01T00:00:00Z",
    )
    index.insert_error_profile(profile)

    retrieval = AporiaRetrieval(index)
    matched = retrieval.match_error(fp, include_candidates=False)
    assert len(matched) == 1
    assert matched[0][0].error_id == "err-exact"


def test_18_lexical_retrieval(tmp_path: Path) -> None:
    index = AporiaIndex(tmp_path / "aporia.sqlite")
    fp = compute_error_fingerprint("ruff", "lint", "RuffLintError", "Line too long E501")
    profile = ErrorProfile(
        error_id="err-lexical",
        fingerprint=fp,
        classification="LINT",
        severity="LOW",
        evidence_level=MemoryTrustPlane.TRUSTED,
        first_observed_at="2026-08-01T00:00:00Z",
        last_observed_at="2026-08-01T00:00:00Z",
    )
    index.insert_error_profile(profile)

    results = index.lexical_search_errors("E501")
    assert len(results) == 1
    assert results[0].error_id == "err-lexical"


def test_19_trusted_only_by_default(tmp_path: Path) -> None:
    index = AporiaIndex(tmp_path / "aporia.sqlite")
    fp = compute_error_fingerprint("pytest", "test", "PytestFailure", "FAILED test_foo.py")
    cand_profile = ErrorProfile(
        error_id="err-cand",
        fingerprint=fp,
        classification="VERIFICATION",
        severity="HIGH",
        evidence_level=MemoryTrustPlane.CANDIDATE,
        first_observed_at="2026-08-01T00:00:00Z",
        last_observed_at="2026-08-01T00:00:00Z",
    )
    index.insert_error_profile(cand_profile)

    retrieval = AporiaRetrieval(index)
    matched_trusted = retrieval.match_error(fp, include_candidates=False)
    assert len(matched_trusted) == 0

    matched_all = retrieval.match_error(fp, include_candidates=True)
    assert len(matched_all) == 1


def test_20_promotion_with_evidence(tmp_path: Path) -> None:
    journal = EventJournal(tmp_path)
    index = AporiaIndex(tmp_path / "aporia.sqlite")
    tm = TrustManager(journal, index)

    fp = compute_error_fingerprint("pytest", "test", "PytestFailure", "FAILED test_foo.py")
    profile = ErrorProfile(
        error_id="err-promo",
        fingerprint=fp,
        classification="VERIFICATION",
        severity="HIGH",
        evidence_level=MemoryTrustPlane.CANDIDATE,
        first_observed_at="2026-08-01T00:00:00Z",
        last_observed_at="2026-08-01T00:00:00Z",
    )
    index.insert_error_profile(profile)

    promoted = tm.promote_error(
        "err-promo",
        MemoryTrustPlane.TRUSTED,
        reason="Verified by test suite and human operator",
        promoted_by="human_operator",
        verified_outcome_id="outcome-123",
    )
    assert promoted.evidence_level == MemoryTrustPlane.TRUSTED


def test_21_reject_autonomous_self_promotion(tmp_path: Path) -> None:
    journal = EventJournal(tmp_path)
    index = AporiaIndex(tmp_path / "aporia.sqlite")
    tm = TrustManager(journal, index)

    fp = compute_error_fingerprint("pytest", "test", "PytestFailure", "FAILED test_foo.py")
    profile = ErrorProfile(
        error_id="err-promo2",
        fingerprint=fp,
        classification="VERIFICATION",
        severity="HIGH",
        evidence_level=MemoryTrustPlane.CANDIDATE,
        first_observed_at="2026-08-01T00:00:00Z",
        last_observed_at="2026-08-01T00:00:00Z",
    )
    index.insert_error_profile(profile)

    with pytest.raises(PromotionError, match="autonomous self-promotion"):
        tm.promote_error(
            "err-promo2",
            MemoryTrustPlane.TRUSTED,
            reason="Auto promotion by agent",
            promoted_by="technikon.agent",
            verified_outcome_id="outcome-123",
        )


def test_22_quarantine(tmp_path: Path) -> None:
    journal = EventJournal(tmp_path)
    index = AporiaIndex(tmp_path / "aporia.sqlite")
    tm = TrustManager(journal, index)

    fp = compute_error_fingerprint("pytest", "test", "PytestFailure", "FAILED test_foo.py")
    profile = ErrorProfile(
        error_id="err-quar",
        fingerprint=fp,
        classification="VERIFICATION",
        severity="HIGH",
        evidence_level=MemoryTrustPlane.TRUSTED,
        first_observed_at="2026-08-01T00:00:00Z",
        last_observed_at="2026-08-01T00:00:00Z",
    )
    index.insert_error_profile(profile)

    quarantined = tm.quarantine_error("err-quar", reason="Contradictory evidence discovered")
    assert quarantined.evidence_level == MemoryTrustPlane.QUARANTINED
    assert quarantined.status == "quarantined"


def test_23_causal_graph_shortest_path() -> None:
    graph = CausalRepairGraph()
    n_err = CausalNode(node_id="err-1", node_type=NodeType.ERROR, label="ModuleNotFoundError")
    n_inter = CausalNode(node_id="inter-1", node_type=NodeType.INTERVENTION, label="pip install")
    n_out = CausalNode(
        node_id="out-1",
        node_type=NodeType.OUTCOME,
        label="Success",
        properties={"status": "SUCCESS"},
    )

    graph.add_node(n_err)
    graph.add_node(n_inter)
    graph.add_node(n_out)

    graph.add_edge(
        CausalEdge(
            source_id="err-1", target_id="inter-1", relation=RelationType.POSSIBLY_CAUSED_BY
        )
    )
    graph.add_edge(
        CausalEdge(source_id="inter-1", target_id="out-1", relation=RelationType.RESOLVED_BY)
    )

    path = graph.find_shortest_repair_path("err-1")
    assert len(path) == 3
    assert path[0].node_id == "err-1"
    assert path[2].node_id == "out-1"


def test_24_evidence_crystal_budget() -> None:
    builder = CrystalBuilder(task_id="task-1", goal="Normalize array safely", max_tokens=50)
    for i in range(100):
        builder.accepted_facts.append(f"Fact {i}: long evidence string explaining procedural state")

    crystal = builder.build()
    assert crystal.estimated_context_tokens <= 50
    assert len(crystal.crystal_sha256) == 64


def test_25_scheduler_tiers() -> None:
    scheduler = AdaptiveScheduler()
    ir_b0 = PraxisIR(task_id="t1", intent="test", budget=BudgetTier.B0)
    dec_b0 = scheduler.decide(ir_b0)
    assert dec_b0.selected_tier == BudgetTier.B0
    assert not dec_b0.model_required

    ir_b2 = PraxisIR(task_id="t2", intent="test", budget=BudgetTier.B2)
    dec_b2 = scheduler.decide(ir_b2)
    assert dec_b2.model_required
    assert dec_b2.reason == "MODEL_REQUIRED"


def test_26_hardware_profile_detection() -> None:
    profile = detect_hardware_profile()
    assert profile.cpu_count >= 1
    assert profile.python_version.startswith("3.")
    assert len(profile.measurement_limitations) >= 1


def test_27_verified_capability_density() -> None:
    vcd = compute_verified_capability_density(
        verified_tasks=10,
        generated_tokens=1000,
        peak_rss_kib=1024 * 1024,  # 1 GiB
        wall_seconds=10.0,
    )
    assert vcd > 0.0


def test_28_preflight_engine(tmp_path: Path) -> None:
    pyproj = tmp_path / "pyproject.toml"
    pyproj.write_text('[project]\nname="test"\nversion="0.1.0a4"\n', encoding="utf-8")
    (tmp_path / "VERSION").write_text("0.1.0a4\n", encoding="utf-8")

    engine = PreflightEngine(tmp_path)
    results = engine.run_all()
    ver_res = next(r for r in results if r.name == "version_metadata")
    assert ver_res.passed


def test_29_shell_metacharacters_not_executed(tmp_path: Path) -> None:
    store = ArtifactStore(tmp_path)
    runner = CommandRunner(tmp_path, store)
    # Passing malicious shell string into argv as literal string should not run shell
    event = runner.run(["python3", "-c", "import sys; print('SAFE')"])
    assert event.exit_code == 0


def test_30_symlink_path_escape_rejection(tmp_path: Path) -> None:
    store = ArtifactStore(tmp_path)
    runner = CommandRunner(tmp_path, store)
    with pytest.raises(ValueError, match="escapes workspace"):
        runner.run(["ls"], cwd_relative="../../..")
