from __future__ import annotations

from pathlib import Path

from ..errors import ManifestError
from .package_loader import load_recipe_package
from .sqlite_registry import SQLiteRegistry


class RegistryCompiler:
    def __init__(self, recipes_root: Path, registry: SQLiteRegistry) -> None:
        self.recipes_root = recipes_root
        self.registry = registry

    def discover(self) -> list[Path]:
        if not self.recipes_root.is_dir():
            raise ManifestError(f"recipes root not found: {self.recipes_root}")
        return sorted(path.parent for path in self.recipes_root.rglob("manifest.yaml"))

    def compile(self) -> tuple[int, str]:
        packages = self.discover()
        compiled = [load_recipe_package(package) for package in packages]
        seen: set[tuple[str, str]] = set()
        alias_owner: dict[str, str] = {}
        known_ids = {item.manifest.id for item in compiled}
        for item in compiled:
            key = (item.manifest.id, item.manifest.version)
            if key in seen:
                raise ManifestError(f"duplicate recipe version: {key[0]}@{key[1]}")
            seen.add(key)
            for alias in item.manifest.aliases:
                normalized = alias.casefold()
                owner = alias_owner.get(normalized)
                if owner is not None and owner != item.manifest.id:
                    raise ManifestError(
                        f"alias collision: {alias!r} belongs to both {owner} and {item.manifest.id}"
                    )
                alias_owner[normalized] = item.manifest.id
            for relationship in item.manifest.relationships:
                if relationship.target_recipe_id not in known_ids:
                    raise ManifestError(
                        f"unknown relationship target {relationship.target_recipe_id!r} "
                        f"in {item.manifest.id}"
                    )
        self.registry.initialize()
        registry_hash = self.registry.replace_all(compiled)
        return len(compiled), registry_hash
