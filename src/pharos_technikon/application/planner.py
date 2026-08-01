from __future__ import annotations

import ast
import uuid
from pathlib import Path
from typing import Any

from packaging.specifiers import SpecifierSet
from packaging.version import Version

from ..errors import SymbolConflictError
from ..hashing import sha256_file
from ..models import ApplicationPlan
from ..paths import resolve_inside
from ..registry.sqlite_registry import SQLiteRegistry
from ..rendering.parameters import ParameterResolver
from ..rendering.renderer import RestrictedRenderer
from ..repository.generated import GeneratedFileDetector
from ..repository.models import RepositoryProfile
from ..repository.profiler import RepositoryProfiler
from ..repository.symbols import SymbolIndex


def _is_python_compatible(recipe_spec: str | None, repo_spec: str | None) -> bool:
    if not recipe_spec or not repo_spec:
        return True
    try:
        r_spec = SpecifierSet(recipe_spec)
        p_spec = SpecifierSet(repo_spec)
        sample_versions = ("3.9", "3.10", "3.11", "3.12", "3.13", "3.14")
        return any(Version(v) in r_spec and Version(v) in p_spec for v in sample_versions)
    except Exception:
        return True


class ApplicationPlanner:
    def __init__(
        self,
        registry: SQLiteRegistry,
        profiler: RepositoryProfiler | None = None,
    ) -> None:
        self.registry = registry
        self.profiler = profiler
        self.parameters = ParameterResolver()
        self.renderer = RestrictedRenderer()

    def plan(
        self,
        recipe_id: str,
        *,
        target: Path,
        workspace: Path,
        supplied_parameters: dict[str, Any],
        profile: RepositoryProfile | None = None,
        request_id: str | None = None,
    ) -> ApplicationPlan:
        manifest = self.registry.get_manifest(recipe_id)
        package = self.registry.package_path(recipe_id, manifest.version)
        safe_target = resolve_inside(workspace, target)

        # Profile resolution
        repo_profile = profile or (
            self.profiler.profile() if self.profiler else RepositoryProfiler(workspace).profile()
        )

        try:
            rel_target = safe_target.resolve().relative_to(workspace.resolve()).as_posix()
        except ValueError:
            rel_target = safe_target.name

        # 1. Generated file check
        detector = GeneratedFileDetector(custom_patterns=repo_profile.generated_file_patterns)
        if detector.is_generated(rel_target):
            msg = f"target path is a generated file and cannot be modified: {rel_target}"
            raise ValueError(msg)

        # 2. Compatibility checks (Python version & required dependencies)
        if not _is_python_compatible(manifest.compatibility.python, repo_profile.python_constraint):
            raise ValueError(f"python version mismatch for recipe '{recipe_id}'")

        if manifest.compatibility.dependencies:
            declared_deps = {dep.name.lower() for dep in repo_profile.dependencies}
            for opt_group in repo_profile.optional_dependency_groups.values():
                declared_deps.update(d.lower() for d in opt_group)

            for req_dep in manifest.compatibility.dependencies:
                if req_dep.lower() not in declared_deps:
                    msg = f"repository is missing dependency '{req_dep}' for recipe '{recipe_id}'"
                    raise ValueError(msg)

        target_hash = sha256_file(safe_target) if safe_target.is_file() else None
        resolved = self.parameters.resolve(manifest, supplied_parameters)
        template = (package / manifest.payload_path).read_text(encoding="utf-8")
        rendered = self.renderer.render(template, resolved)
        parsed = ast.parse(rendered)
        symbols = tuple(
            node.name
            for node in parsed.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        )
        if not symbols:
            raise ValueError("rendered payload must declare a top-level function or class")

        # 3. Symbol collision check
        symbol_index = SymbolIndex(repo_profile.top_level_symbols)
        for sym in symbols:
            collisions = symbol_index.find_exact(sym)
            for c in collisions:
                if c.relative_path != rel_target:
                    msg = f"symbol '{sym}' collides with existing symbol in {c.relative_path}"
                    raise SymbolConflictError(msg)

        if safe_target.is_file():
            from .python_ast import _normalized, _top_level_symbols

            existing_syms = _top_level_symbols(safe_target.read_text(encoding="utf-8"))
            rendered_syms = _top_level_symbols(rendered)
            for sym_name, node in rendered_syms.items():
                if (
                    sym_name in existing_syms
                    and _normalized(existing_syms[sym_name]) != _normalized(node)
                ):
                    raise SymbolConflictError(
                        f"symbol already exists with different implementation: {sym_name}"
                    )

        preconditions = (
            "target remains inside workspace",
            "target hash remains unchanged",
            "repository profile hash remains unchanged",
            "recipe version remains indexed",
        )

        return ApplicationPlan(
            plan_id=f"plan-{uuid.uuid4().hex[:12]}",
            request_id=request_id or f"req-{uuid.uuid4().hex[:12]}",
            recipe_id=manifest.id,
            recipe_version=manifest.version,
            workspace=str(workspace.resolve()),
            target_path=str(safe_target),
            operation=manifest.application.operation,
            resolved_parameters=resolved,
            rendered_payload=rendered,
            required_imports=manifest.application.required_imports,
            expected_symbols=symbols,
            preconditions=preconditions,
            risk_level=manifest.risk_level,
            confidence=1.0,
            registry_hash=self.registry.registry_hash(),
            target_file_sha256_before=target_hash,
            profile_sha256=repo_profile.profile_sha256,
        )
