from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from ..hashing import canonical_json_hash
from .configuration import detect_configuration
from .conventions import detect_import_conventions
from .dependencies import extract_dependencies
from .generated import DEFAULT_GENERATED_PATTERNS
from .languages import LanguageDetector
from .models import RepositoryProfile
from .symbols import SymbolIndex

EXCLUDE_DIRS: set[str] = {
    ".git",
    ".venv",
    "venv",
    ".tox",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "__pycache__",
    "node_modules",
    "build",
    "dist",
    ".technikon",
    ".ppm",
    "site-packages",
}


class RepositoryProfiler:
    def __init__(
        self,
        root: str | Path,
        *,
        max_depth: int = 10,
        max_files: int = 5000,
    ) -> None:
        self.root = Path(root).expanduser().resolve()
        self.max_depth = max_depth
        self.max_files = max_files

    def profile(self) -> RepositoryProfile:
        if not self.root.is_dir():
            raise ValueError(f"repository root directory does not exist: {self.root}")

        config_res = detect_configuration(self.root)
        deps, opt_groups, dep_files = extract_dependencies(self.root)

        python_files = self._collect_python_files()
        source_roots, test_roots, package_roots = self._detect_roots(python_files)

        symbol_index, symbol_warnings = SymbolIndex.build_from_files(self.root, python_files)
        conventions = detect_import_conventions(self.root, python_files)

        gen_patterns = tuple(
            dict.fromkeys((*DEFAULT_GENERATED_PATTERNS, *config_res.custom_generated_patterns))
        )

        all_warnings = tuple(
            dict.fromkeys((*config_res.warnings, *symbol_warnings))
        )

        lang_inventory = LanguageDetector(self.root).build_inventory()

        profile_obj = RepositoryProfile(
            repository_id=self.root.name,
            root=self.root.as_posix(),
            profile_version="1.0.0",
            profile_sha256="",
            python_constraint=config_res.python_constraint,
            source_roots=tuple(sorted(source_roots)),
            test_roots=tuple(sorted(test_roots)),
            package_roots=tuple(sorted(package_roots)),
            configuration_files=tuple(sorted(config_res.configuration_files)),
            dependency_files=tuple(sorted(dep_files)),
            dependencies=deps,
            optional_dependency_groups=opt_groups,
            formatter=config_res.formatter,
            linters=tuple(sorted(config_res.linters)),
            typecheckers=tuple(sorted(config_res.typecheckers)),
            test_runners=tuple(sorted(config_res.test_runners)),
            top_level_symbols=symbol_index.symbols,
            generated_file_patterns=gen_patterns,
            import_conventions=conventions,
            language_inventory=lang_inventory,
            warnings=all_warnings,
            unsupported_configuration=tuple(sorted(config_res.unsupported_configuration)),
        )

        data = profile_obj.model_dump(mode="json")
        data.pop("profile_sha256", None)
        sha256 = canonical_json_hash(data)

        return profile_obj.model_copy(update={"profile_sha256": sha256})

    def _collect_python_files(self) -> list[Path]:
        files: list[Path] = []
        for path in self.root.rglob("*.py"):
            try:
                rel = path.relative_to(self.root)
            except ValueError:
                continue

            if any(part in EXCLUDE_DIRS for part in rel.parts):
                continue
            if len(rel.parts) > self.max_depth:
                continue

            files.append(path)
            if len(files) >= self.max_files:
                break
        return sorted(files)

    def _detect_roots(self, python_files: Sequence[Path]) -> tuple[list[str], list[str], list[str]]:
        source_roots: set[str] = set()
        test_roots: set[str] = set()
        package_roots: set[str] = set()

        if (self.root / "src").is_dir():
            source_roots.add("src")

        for test_dir in ("tests", "test"):
            if (self.root / test_dir).is_dir():
                test_roots.add(test_dir)

        for py_file in python_files:
            try:
                rel = py_file.relative_to(self.root)
            except ValueError:
                continue

            if py_file.name == "__init__.py":
                pkg_dir = rel.parent.as_posix()
                if pkg_dir and pkg_dir != ".":
                    package_roots.add(pkg_dir)

            if not source_roots and len(rel.parts) > 1:
                top = rel.parts[0]
                if top not in ("tests", "test", "docs", "benchmarks", "examples", "scripts"):
                    source_roots.add(top)

        if not source_roots:
            source_roots.add(".")

        return sorted(source_roots), sorted(test_roots), sorted(package_roots)
