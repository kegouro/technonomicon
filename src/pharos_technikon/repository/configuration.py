from __future__ import annotations

import configparser
import contextlib
import tomllib
from pathlib import Path
from typing import Any


class ConfigurationResult:
    def __init__(self) -> None:
        self.configuration_files: list[str] = []
        self.python_constraint: str | None = None
        self.source_roots: list[str] = []
        self.test_roots: list[str] = []
        self.package_roots: list[str] = []

        self.formatter: str | None = None
        self.linters: list[str] = []
        self.typecheckers: list[str] = []
        self.test_runners: list[str] = []

        self.custom_generated_patterns: list[str] = []
        self.warnings: list[str] = []
        self.unsupported_configuration: list[str] = []


def parse_pyproject_toml(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        content = path.read_bytes()
        return tomllib.loads(content.decode("utf-8"))
    except Exception:
        return {}


def parse_ini_file(path: Path) -> configparser.ConfigParser:
    config = configparser.ConfigParser()
    if path.is_file():
        with contextlib.suppress(Exception):
            config.read(path, encoding="utf-8")
    return config


def detect_configuration(root: Path) -> ConfigurationResult:
    res = ConfigurationResult()

    pyproject_path = root / "pyproject.toml"
    setup_cfg_path = root / "setup.cfg"
    tox_ini_path = root / "tox.ini"
    pytest_ini_path = root / "pytest.ini"

    pyproject_data = parse_pyproject_toml(pyproject_path) if pyproject_path.exists() else {}
    setup_cfg = parse_ini_file(setup_cfg_path) if setup_cfg_path.exists() else None
    tox_ini = parse_ini_file(tox_ini_path) if tox_ini_path.exists() else None

    # Track discovered configuration files
    for config_filename in (
        "pyproject.toml",
        "setup.cfg",
        "tox.ini",
        "pytest.ini",
        "ruff.toml",
        ".ruff.toml",
        "mypy.ini",
        ".mypy.ini",
        "pyrightconfig.json",
        ".flake8",
        ".isort.cfg",
    ):
        if (root / config_filename).is_file():
            res.configuration_files.append(config_filename)

    # 1. Python constraint
    pyproject_python = (
        pyproject_data.get("project", {}).get("requires-python")
        or pyproject_data.get("tool", {}).get("poetry", {}).get("dependencies", {}).get("python")
    )

    setup_cfg_python = None
    if setup_cfg and setup_cfg.has_section("options"):
        setup_cfg_python = setup_cfg.get("options", "python_requires", fallback=None)

    if pyproject_python:
        res.python_constraint = pyproject_python
        if setup_cfg_python and setup_cfg_python != pyproject_python:
            msg = (
                f"Conflicting Python constraint: pyproject.toml specifies '{pyproject_python}' "
                f"while setup.cfg specifies '{setup_cfg_python}'. Using pyproject.toml."
            )
            res.warnings.append(msg)
    elif setup_cfg_python:
        res.python_constraint = setup_cfg_python

    # 2. Toolchain detection
    has_ruff_file = (root / "ruff.toml").is_file() or (root / ".ruff.toml").is_file()
    has_ruff_pyproject = "ruff" in pyproject_data.get("tool", {})

    if has_ruff_file or has_ruff_pyproject:
        res.formatter = "ruff"
    elif "black" in pyproject_data.get("tool", {}):
        res.formatter = "black"

    linters: set[str] = set()
    if has_ruff_file or has_ruff_pyproject:
        linters.add("ruff")
    has_flake8_cfg = setup_cfg and setup_cfg.has_section("flake8")
    has_flake8_tox = tox_ini and tox_ini.has_section("flake8")
    if (root / ".flake8").is_file() or has_flake8_cfg or has_flake8_tox:
        linters.add("flake8")
    res.linters = sorted(linters)

    typecheckers: set[str] = set()
    has_mypy_file = (root / "mypy.ini").is_file() or (root / ".mypy.ini").is_file()
    has_mypy_pyproject = "mypy" in pyproject_data.get("tool", {})
    has_mypy_cfg = setup_cfg and setup_cfg.has_section("mypy")
    if has_mypy_file or has_mypy_pyproject or has_mypy_cfg:
        typecheckers.add("mypy")
    if (root / "pyrightconfig.json").is_file() or "pyright" in pyproject_data.get("tool", {}):
        typecheckers.add("pyright")
    res.typecheckers = sorted(typecheckers)

    test_runners: set[str] = set()
    has_pytest_pyproject = "pytest" in pyproject_data.get("tool", {})
    has_pytest_cfg = setup_cfg and setup_cfg.has_section("tool:pytest")
    if pytest_ini_path.is_file() or has_pytest_pyproject or has_pytest_cfg:
        test_runners.add("pytest")
    if tox_ini_path.is_file() or (setup_cfg and setup_cfg.has_section("tox")):
        test_runners.add("tox")
    if (root / "noxfile.py").is_file():
        test_runners.add("nox")
    res.test_runners = sorted(test_runners)

    # Custom generated patterns from pyproject.toml
    # Precedence: tool.pharos-technikon.repository > tool.pharos-procedural-memory.repository
    tool_cfg = pyproject_data.get("tool", {})
    if isinstance(tool_cfg, dict):
        new_repo_cfg = (
            tool_cfg.get("pharos-technikon", {}).get("repository")
            if isinstance(tool_cfg.get("pharos-technikon"), dict)
            else None
        )
        old_repo_cfg = (
            tool_cfg.get("pharos-procedural-memory", {}).get("repository")
            if isinstance(tool_cfg.get("pharos-procedural-memory"), dict)
            else None
        )

        new_patterns = (
            new_repo_cfg.get("generated-patterns")
            if isinstance(new_repo_cfg, dict)
            else None
        )
        old_patterns = (
            old_repo_cfg.get("generated-patterns")
            if isinstance(old_repo_cfg, dict)
            else None
        )

        if new_patterns is not None and old_patterns is not None:
            res.warnings.append(
                "Both [tool.pharos-technikon.repository] and deprecated "
                "[tool.pharos-procedural-memory.repository] sections exist in pyproject.toml. "
                "Using [tool.pharos-technikon.repository]."
            )
            if isinstance(new_patterns, list):
                res.custom_generated_patterns = [str(p) for p in new_patterns]
        elif new_patterns is not None:
            if isinstance(new_patterns, list):
                res.custom_generated_patterns = [str(p) for p in new_patterns]
        elif old_patterns is not None:
            res.warnings.append(
                "[tool.pharos-procedural-memory.repository] is deprecated. "
                "Migrate to [tool.pharos-technikon.repository]."
            )
            if isinstance(old_patterns, list):
                res.custom_generated_patterns = [str(p) for p in old_patterns]

    # Check setup.py warning if setup.py is present
    if (root / "setup.py").is_file():
        msg = "setup.py present (not executed; static inspection used)"
        res.unsupported_configuration.append(msg)

    return res
