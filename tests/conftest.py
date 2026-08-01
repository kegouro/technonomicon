from __future__ import annotations

from pathlib import Path

import pytest

from pharos_technikon.registry.compiler import RegistryCompiler
from pharos_technikon.registry.sqlite_registry import SQLiteRegistry


@pytest.fixture()
def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


@pytest.fixture()
def registry(tmp_path: Path, project_root: Path) -> SQLiteRegistry:
    instance = SQLiteRegistry(tmp_path / "registry.sqlite")
    RegistryCompiler(project_root / "recipes", instance).compile()
    return instance
