from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import yaml

from pharos_technikon.errors import ManifestError
from pharos_technikon.registry.compiler import RegistryCompiler
from pharos_technikon.registry.sqlite_registry import SQLiteRegistry


def test_alias_collision_rejected(tmp_path: Path, project_root: Path) -> None:
    recipes = tmp_path / 'recipes'
    first = project_root / 'recipes/scientific/numpy/normalize_axis'
    second = project_root / 'recipes/scientific/numpy/safe_divide'
    shutil.copytree(first, recipes / 'first')
    shutil.copytree(second, recipes / 'second')
    manifest_path = recipes / 'second/manifest.yaml'
    manifest = yaml.safe_load(manifest_path.read_text(encoding='utf-8'))
    manifest['aliases'].append('normalize_rows')
    manifest_path.write_text(yaml.safe_dump(manifest, sort_keys=False), encoding='utf-8')
    with pytest.raises(ManifestError, match='alias collision'):
        RegistryCompiler(recipes, SQLiteRegistry(tmp_path / 'registry.sqlite')).compile()
