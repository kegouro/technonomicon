from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

import pharos_procedural_memory.repository as old_repo
import pharos_technikon.repository as new_repo
from pharos_procedural_memory.cli import main as ppm_cli_main
from pharos_technikon.application.planner import ApplicationPlanner
from pharos_technikon.application.transaction import ApplicationTransaction
from pharos_technikon.cli import main as technikon_cli_main
from pharos_technikon.enums import ResolutionStatus
from pharos_technikon.errors import StalePlanError, SymbolConflictError
from pharos_technikon.models import ApplicationPlan
from pharos_technikon.repository.generated import GeneratedFileDetector
from pharos_technikon.repository.models import RepositoryProfile as NewProfile
from pharos_technikon.repository.profiler import RepositoryProfiler
from pharos_technikon.retrieval.resolver import RecipeResolver


def test_fusion_1_canonical_repository_imports() -> None:
    assert hasattr(new_repo, "RepositoryProfile")
    assert hasattr(new_repo, "RepositoryProfiler")
    assert hasattr(new_repo, "SymbolIndex")


def test_fusion_2_legacy_repository_wrapper_imports() -> None:
    assert hasattr(old_repo, "RepositoryProfile")
    assert hasattr(old_repo, "RepositoryProfiler")
    assert hasattr(old_repo, "SymbolIndex")


def test_fusion_3_class_identity_match() -> None:
    assert old_repo.RepositoryProfile is NewProfile
    assert old_repo.RepositoryProfiler is RepositoryProfiler


def test_fusion_4_technikon_cli_repo_inspect(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text('[project]\nname="t1"\n', encoding="utf-8")
    out_file = tmp_path / "t_profile.json"
    rc = technikon_cli_main(["repo", "inspect", str(tmp_path), "--output", str(out_file)])
    assert rc == 0
    assert out_file.is_file()
    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert "profile_sha256" in data


def test_fusion_5_ppm_cli_repo_inspect(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text('[project]\nname="p1"\n', encoding="utf-8")
    out_file = tmp_path / "p_profile.json"
    rc = ppm_cli_main(["repo", "inspect", str(tmp_path), "--output", str(out_file)])
    assert rc == 0
    assert out_file.is_file()
    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert "profile_sha256" in data


def test_fusion_6_canonical_config_works(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        """
[tool.pharos-technikon.repository]
generated-patterns = ["gen_canon/**"]
""",
        encoding="utf-8",
    )
    profile = RepositoryProfiler(tmp_path).profile()
    detector = GeneratedFileDetector(profile.generated_file_patterns)
    assert detector.is_generated("gen_canon/code.py")


def test_fusion_7_legacy_config_works_as_fallback(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        """
[tool.pharos-procedural-memory.repository]
generated-patterns = ["gen_legacy/**"]
""",
        encoding="utf-8",
    )
    profile = RepositoryProfiler(tmp_path).profile()
    detector = GeneratedFileDetector(profile.generated_file_patterns)
    assert detector.is_generated("gen_legacy/code.py")
    assert any("deprecated" in w for w in profile.warnings)


def test_fusion_8_both_configs_precedence_and_warning(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        """
[tool.pharos-technikon.repository]
generated-patterns = ["new_gen/**"]

[tool.pharos-procedural-memory.repository]
generated-patterns = ["old_gen/**"]
""",
        encoding="utf-8",
    )
    profile = RepositoryProfiler(tmp_path).profile()
    detector = GeneratedFileDetector(profile.generated_file_patterns)
    assert detector.is_generated("new_gen/code.py")
    assert not detector.is_generated("old_gen/code.py")
    assert any("Using [tool.pharos-technikon.repository]" in w for w in profile.warnings)


def test_fusion_9_profile_sha256_changes_on_config_change(tmp_path: Path) -> None:
    cfg = tmp_path / "pyproject.toml"
    cfg.write_text('[project]\nname="a"\ndependencies=["numpy"]\n', encoding="utf-8")
    p1 = RepositoryProfiler(tmp_path).profile()

    cfg.write_text('[project]\nname="a"\ndependencies=["scipy"]\n', encoding="utf-8")
    p2 = RepositoryProfiler(tmp_path).profile()

    assert p1.profile_sha256 != p2.profile_sha256


def test_fusion_10_old_plan_without_profile_sha256_deserializes(registry, tmp_path: Path) -> None:
    target = tmp_path / "app.py"
    target.write_text("from __future__ import annotations\n", encoding="utf-8")
    planner = ApplicationPlanner(registry)
    plan = planner.plan(
        "python.atomic_text_write",
        target=target,
        workspace=tmp_path,
        supplied_parameters={"function_name": "safe_write"},
    )
    data = plan.model_dump(mode="json")
    data.pop("profile_sha256", None)  # Simulate legacy plan without profile_sha256
    old_plan = ApplicationPlan.model_validate(data)
    assert old_plan.profile_sha256 is None

    # Should execute without error if target file is unchanged
    report = ApplicationTransaction().execute(old_plan, dry_run=True)
    assert report.status.value == "DRY_RUN"


def test_fusion_11_plan_invalidated_when_profile_changes(registry, tmp_path: Path) -> None:
    cfg = tmp_path / "pyproject.toml"
    cfg.write_text('[project]\nname="a"\ndependencies=["numpy"]\n', encoding="utf-8")
    target = tmp_path / "app.py"
    target.write_text("from __future__ import annotations\n", encoding="utf-8")

    planner = ApplicationPlanner(registry)
    plan = planner.plan(
        "python.atomic_text_write",
        target=target,
        workspace=tmp_path,
        supplied_parameters={"function_name": "safe_write"},
    )

    # Mutate profile by changing dependencies
    cfg.write_text('[project]\nname="a"\ndependencies=["pandas"]\n', encoding="utf-8")

    with pytest.raises(StalePlanError, match="repository profile hash changed"):
        ApplicationTransaction().execute(plan)


def test_fusion_12_generated_file_blocked(registry, tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[tool.pharos-technikon.repository]\ngenerated-patterns=["build/**"]\n',
        encoding="utf-8",
    )
    target = tmp_path / "build" / "out.py"
    target.parent.mkdir()

    planner = ApplicationPlanner(registry)
    with pytest.raises(ValueError, match="generated file"):
        planner.plan(
            "python.atomic_text_write",
            target=target,
            workspace=tmp_path,
            supplied_parameters={"function_name": "write_out"},
        )


def test_fusion_13_missing_dependency_produces_incompatible(registry, tmp_path: Path) -> None:
    pyproj = tmp_path / "pyproject.toml"
    pyproj.write_text('[project]\nname="nodeps"\ndependencies=[]\n', encoding="utf-8")
    profile = RepositoryProfiler(tmp_path).profile()
    resolver = RecipeResolver(registry)
    res = resolver.search("normalize arrays safely", profile=profile)
    assert res.status is ResolutionStatus.INCOMPATIBLE


def test_fusion_14_exact_symbol_collision_blocked(registry, tmp_path: Path) -> None:
    (tmp_path / "core.py").write_text("def atomic_write_text(): pass\n", encoding="utf-8")
    target = tmp_path / "other.py"

    planner = ApplicationPlanner(registry)
    with pytest.raises(SymbolConflictError, match="collides with existing symbol"):
        planner.plan(
            "python.atomic_text_write",
            target=target,
            workspace=tmp_path,
            supplied_parameters={"function_name": "atomic_write_text"},
        )


def test_fusion_15_nomodel_path_intact(registry, tmp_path: Path) -> None:
    target = tmp_path / "app.py"
    target.write_text("from __future__ import annotations\n", encoding="utf-8")
    planner = ApplicationPlanner(registry)
    plan = planner.plan(
        "python.atomic_text_write",
        target=target,
        workspace=tmp_path,
        supplied_parameters={"function_name": "nomodel_func"},
    )
    report = ApplicationTransaction().execute(plan)
    assert report.status.value in {"VERIFIED", "NO_CHANGE"}


def test_fusion_16_immutable_contracts_checksum(pytestconfig) -> None:
    root = Path(pytestconfig.rootpath)
    json_path = root / "contracts" / "immutable_contracts.json"
    sha_path = root / "contracts" / "immutable_contracts.sha256"

    content = json_path.read_bytes()
    expected_sha = sha_path.read_text(encoding="utf-8").strip().split()[0]
    actual_sha = hashlib.sha256(content).hexdigest()

    assert actual_sha == expected_sha


def test_fusion_17_no_duplicated_implementations(pytestconfig) -> None:
    root = Path(pytestconfig.rootpath)
    legacy_dir = root / "src" / "pharos_procedural_memory"
    for py_file in legacy_dir.rglob("*.py"):
        text = py_file.read_text(encoding="utf-8")
        assert "from pharos_technikon" in text or "import pharos_technikon" in text, (
            f"File {py_file} does not appear to be a thin wrapper around pharos_technikon"
        )
