from __future__ import annotations

from typing import Literal

from pydantic import Field

from ..models import FrozenModel
from .languages import LanguageInventory


class SymbolLocation(FrozenModel):
    qualified_name: str
    name: str
    kind: Literal["function", "async_function", "class", "variable"]
    relative_path: str
    line: int
    is_public: bool
    signature_summary: str | None = None


class DependencySpec(FrozenModel):
    name: str
    constraint: str | None = None
    kind: Literal["runtime", "dev", "test", "optional", "unknown"] = "runtime"
    group: str | None = None
    source_file: str


class ImportConventions(FrozenModel):
    future_annotations: bool = False
    observed_aliases: dict[str, str] = Field(default_factory=dict)
    prefer_relative: bool = False
    import_group_order: tuple[str, ...] = ()


class RepositoryProfile(FrozenModel):
    repository_id: str
    root: str
    profile_version: str = "1.0.0"
    profile_sha256: str = ""

    python_constraint: str | None = None
    source_roots: tuple[str, ...] = ()
    test_roots: tuple[str, ...] = ()
    package_roots: tuple[str, ...] = ()

    configuration_files: tuple[str, ...] = ()
    dependency_files: tuple[str, ...] = ()
    dependencies: tuple[DependencySpec, ...] = ()
    optional_dependency_groups: dict[str, tuple[str, ...]] = Field(default_factory=dict)

    formatter: str | None = None
    linters: tuple[str, ...] = ()
    typecheckers: tuple[str, ...] = ()
    test_runners: tuple[str, ...] = ()

    top_level_symbols: tuple[SymbolLocation, ...] = ()
    generated_file_patterns: tuple[str, ...] = ()
    import_conventions: ImportConventions = Field(default_factory=ImportConventions)
    language_inventory: LanguageInventory = Field(default_factory=LanguageInventory)

    warnings: tuple[str, ...] = ()
    unsupported_configuration: tuple[str, ...] = ()
