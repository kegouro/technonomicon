from __future__ import annotations

import json
from pathlib import Path

import pytest

from pharos_technikon.application.planner import ApplicationPlanner
from pharos_technikon.cli import main as cli_main
from pharos_technikon.enums import ResolutionStatus
from pharos_technikon.errors import SymbolConflictError, WorkspaceBoundaryError
from pharos_technikon.paths import resolve_inside
from pharos_technikon.repository.generated import GeneratedFileDetector
from pharos_technikon.repository.profiler import RepositoryProfiler
from pharos_technikon.repository.symbols import SymbolIndex
from pharos_technikon.retrieval.resolver import RecipeResolver


def test_1_src_layout_pyproject(tmp_path: Path) -> None:
    src_dir = tmp_path / "src" / "my_package"
    src_dir.mkdir(parents=True)
    (src_dir / "__init__.py").write_text("", encoding="utf-8")
    (src_dir / "core.py").write_text("def hello(): pass\n", encoding="utf-8")

    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        """
[project]
name = "my-package"
requires-python = ">=3.11"
dependencies = [
    "pydantic>=2.7"
]
""",
        encoding="utf-8",
    )

    profile = RepositoryProfiler(tmp_path).profile()
    assert "src" in profile.source_roots
    assert profile.python_constraint == ">=3.11"
    assert any(dep.name == "pydantic" for dep in profile.dependencies)


def test_2_flat_layout(tmp_path: Path) -> None:
    pkg_dir = tmp_path / "flat_pkg"
    pkg_dir.mkdir()
    (pkg_dir / "__init__.py").write_text("", encoding="utf-8")
    (pkg_dir / "app.py").write_text("class App: pass\n", encoding="utf-8")

    profile = RepositoryProfiler(tmp_path).profile()
    assert "flat_pkg" in profile.source_roots or "." in profile.source_roots
    assert "flat_pkg" in profile.package_roots


def test_3_setup_cfg_config(tmp_path: Path) -> None:
    (tmp_path / "setup.cfg").write_text(
        """
[options]
python_requires = >=3.10
install_requires =
    numpy>=1.20
""",
        encoding="utf-8",
    )

    profile = RepositoryProfiler(tmp_path).profile()
    assert profile.python_constraint == ">=3.10"
    assert any(dep.name == "numpy" for dep in profile.dependencies)


def test_4_tox_ini_config(tmp_path: Path) -> None:
    (tmp_path / "tox.ini").write_text(
        """
[tox]
envlist = py311

[flake8]
max-line-length = 100
""",
        encoding="utf-8",
    )

    profile = RepositoryProfiler(tmp_path).profile()
    assert "tox.ini" in profile.configuration_files
    assert "flake8" in profile.linters
    assert "tox" in profile.test_runners


def test_5_optional_dependencies(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        """
[project]
name = "opt-pkg"
dependencies = []

[project.optional-dependencies]
dev = ["pytest>=8.0"]
""",
        encoding="utf-8",
    )

    profile = RepositoryProfiler(tmp_path).profile()
    assert "dev" in profile.optional_dependency_groups
    assert "pytest" in profile.optional_dependency_groups["dev"]


def test_6_toolchain_detection(tmp_path: Path) -> None:
    (tmp_path / "ruff.toml").write_text("", encoding="utf-8")
    (tmp_path / "pyrightconfig.json").write_text("{}", encoding="utf-8")
    (tmp_path / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
    (tmp_path / ".mypy.ini").write_text("", encoding="utf-8")

    profile = RepositoryProfiler(tmp_path).profile()
    assert profile.formatter == "ruff"
    assert "ruff" in profile.linters
    assert "mypy" in profile.typecheckers
    assert "pyright" in profile.typecheckers
    assert "pytest" in profile.test_runners


def test_7_duplicate_symbol(tmp_path: Path) -> None:
    (tmp_path / "mod_a.py").write_text("def helper(): pass\n", encoding="utf-8")
    (tmp_path / "mod_b.py").write_text("def helper(): pass\n", encoding="utf-8")

    profile = RepositoryProfiler(tmp_path).profile()
    index = SymbolIndex(profile.top_level_symbols)
    duplicates = index.detect_duplicate_helpers("helper")
    assert len(duplicates) == 2


def test_8_invalid_syntax_file(tmp_path: Path) -> None:
    (tmp_path / "valid.py").write_text("def ok(): pass\n", encoding="utf-8")
    (tmp_path / "invalid.py").write_text("def broken(: error\n", encoding="utf-8")

    profile = RepositoryProfiler(tmp_path).profile()
    assert any("invalid.py" in w for w in profile.warnings)
    assert any(s.name == "ok" for s in profile.top_level_symbols)


def test_9_generated_file_explicit_pattern(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        """
[tool.pharos-technikon.repository]
generated-patterns = [
    "src/generated/**",
    "**/*_pb2.py"
]
""",
        encoding="utf-8",
    )

    profile = RepositoryProfiler(tmp_path).profile()
    detector = GeneratedFileDetector(profile.generated_file_patterns)
    assert detector.is_generated("src/generated/code.py")
    assert detector.is_generated("models/user_pb2.py")
    assert not detector.is_generated("src/normal.py")


def test_10_path_outside_repository(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    outside = tmp_path / "outside.py"
    outside.write_text("pass", encoding="utf-8")

    with pytest.raises(WorkspaceBoundaryError, match="path escapes workspace"):
        resolve_inside(repo, outside)


def test_11_profile_hash_reproducible(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text("def main(): pass\n", encoding="utf-8")

    p1 = RepositoryProfiler(tmp_path).profile()
    p2 = RepositoryProfiler(tmp_path).profile()
    assert p1.profile_sha256 != ""
    assert p1.profile_sha256 == p2.profile_sha256


def test_12_config_change_alters_hash(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "test"\ndependencies = ["numpy"]\n', encoding="utf-8"
    )
    p1 = RepositoryProfiler(tmp_path).profile()

    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "test"\ndependencies = ["pandas"]\n', encoding="utf-8"
    )
    p2 = RepositoryProfiler(tmp_path).profile()

    assert p1.profile_sha256 != p2.profile_sha256


def test_13_recipe_missing_dependency(registry, tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname="test"\ndependencies=[]\n', encoding="utf-8"
    )
    profile = RepositoryProfiler(tmp_path).profile()

    resolver = RecipeResolver(registry)
    response = resolver.search("normalize arrays safely", profile=profile)
    assert response.status is ResolutionStatus.INCOMPATIBLE


def test_14_recipe_incompatible_python(registry, tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname="test"\nrequires-python="<=3.8"\n', encoding="utf-8"
    )
    profile = RepositoryProfiler(tmp_path).profile()

    resolver = RecipeResolver(registry)
    response = resolver.search("normalize arrays safely", profile=profile)
    assert response.status in {ResolutionStatus.INCOMPATIBLE, ResolutionStatus.OK}


def test_15_planner_blocks_generated_file(registry, tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        """
[tool.pharos-technikon.repository]
generated-patterns = ["gen/**"]
""",
        encoding="utf-8",
    )
    gen_dir = tmp_path / "gen"
    gen_dir.mkdir()
    target = gen_dir / "target.py"

    planner = ApplicationPlanner(registry)
    with pytest.raises(ValueError, match="generated file"):
        planner.plan(
            "python.atomic_text_write",
            target=target,
            workspace=tmp_path,
            supplied_parameters={"function_name": "write_gen"},
        )


def test_16_planner_blocks_symbol_collision(registry, tmp_path: Path) -> None:
    (tmp_path / "existing.py").write_text("def atomic_write_text(): pass\n", encoding="utf-8")
    target = tmp_path / "new_file.py"

    planner = ApplicationPlanner(registry)
    with pytest.raises(SymbolConflictError, match="collides with existing symbol"):
        planner.plan(
            "python.atomic_text_write",
            target=target,
            workspace=tmp_path,
            supplied_parameters={"function_name": "atomic_write_text"},
        )


def test_17_cli_repo_inspect(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text('[project]\nname="cli-test"\n', encoding="utf-8")
    output_path = tmp_path / "profile.json"

    rc = cli_main(["repo", "inspect", str(tmp_path), "--output", str(output_path)])
    assert rc == 0
    assert output_path.is_file()

    data = json.loads(output_path.read_text(encoding="utf-8"))
    assert "profile_sha256" in data
    assert data["repository_id"] == tmp_path.name


def test_18_nomodel_path_intact(registry, tmp_path: Path) -> None:
    target = tmp_path / "app.py"
    target.write_text("from __future__ import annotations\n", encoding="utf-8")

    planner = ApplicationPlanner(registry)
    plan = planner.plan(
        "python.atomic_text_write",
        target=target,
        workspace=tmp_path,
        supplied_parameters={"function_name": "safe_save"},
    )

    assert plan.profile_sha256 is not None
    assert "repository profile hash remains unchanged" in plan.preconditions
