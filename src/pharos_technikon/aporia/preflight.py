from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

from pydantic import Field

from ..models import FrozenModel


class PreflightCheckResult(FrozenModel):
    name: str
    passed: bool
    details: str
    evidence: dict[str, Any] = Field(default_factory=dict)


class PreflightEngine:
    def __init__(self, workspace: Path | str) -> None:
        self.workspace = Path(workspace).expanduser().resolve()

    def run_all(self) -> list[PreflightCheckResult]:
        results: list[PreflightCheckResult] = []
        results.append(self.check_version_metadata())
        results.append(self.check_test_setup())
        results.append(self.check_linter_setup())
        return results

    def check_version_metadata(self) -> PreflightCheckResult:
        pyproject = self.workspace / "pyproject.toml"
        version_file = self.workspace / "VERSION"

        if not pyproject.is_file():
            return PreflightCheckResult(
                name="version_metadata",
                passed=False,
                details="pyproject.toml missing",
            )

        try:
            data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
            pyproj_ver = data.get("project", {}).get("version", "")
            ver_file_content = (
                version_file.read_text(encoding="utf-8").strip() if version_file.is_file() else ""
            )

            match = pyproj_ver == ver_file_content if ver_file_content else True
            return PreflightCheckResult(
                name="version_metadata",
                passed=match,
                details=f"pyproject={pyproj_ver}, VERSION={ver_file_content}",
                evidence={"pyproject_version": pyproj_ver, "version_file": ver_file_content},
            )
        except Exception as exc:
            return PreflightCheckResult(
                name="version_metadata",
                passed=False,
                details=f"Error parsing version metadata: {exc}",
            )

    def check_test_setup(self) -> PreflightCheckResult:
        tests_dir = self.workspace / "tests"
        has_tests = tests_dir.is_dir() and any(tests_dir.glob("test_*.py"))
        return PreflightCheckResult(
            name="test_setup",
            passed=has_tests,
            details=f"tests_dir_exists={tests_dir.is_dir()}",
            evidence={"has_tests": has_tests},
        )

    def check_linter_setup(self) -> PreflightCheckResult:
        pyproject = self.workspace / "pyproject.toml"
        has_ruff = False
        if pyproject.is_file():
            try:
                data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
                has_ruff = "ruff" in data.get("tool", {}) or "mypy" in data.get("tool", {})
            except Exception:
                pass
        return PreflightCheckResult(
            name="linter_setup",
            passed=has_ruff,
            details=f"ruff/mypy_in_pyproject={has_ruff}",
            evidence={"has_linter_config": has_ruff},
        )
