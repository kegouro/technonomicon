from __future__ import annotations

import ast
import uuid
from pathlib import Path
from typing import Any

from ..hashing import sha256_file
from ..models import ApplicationPlan
from ..paths import resolve_inside
from ..registry.sqlite_registry import SQLiteRegistry
from ..rendering.parameters import ParameterResolver
from ..rendering.renderer import RestrictedRenderer


class ApplicationPlanner:
    def __init__(self, registry: SQLiteRegistry) -> None:
        self.registry = registry
        self.parameters = ParameterResolver()
        self.renderer = RestrictedRenderer()

    def plan(
        self,
        recipe_id: str,
        *,
        target: Path,
        workspace: Path,
        supplied_parameters: dict[str, Any],
        request_id: str | None = None,
    ) -> ApplicationPlan:
        manifest = self.registry.get_manifest(recipe_id)
        package = self.registry.package_path(recipe_id, manifest.version)
        safe_target = resolve_inside(workspace, target)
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
            preconditions=(
                "target remains inside workspace",
                "target hash remains unchanged",
                "recipe version remains indexed",
            ),
            risk_level=manifest.risk_level,
            confidence=1.0,
            registry_hash=self.registry.registry_hash(),
            target_file_sha256_before=target_hash,
        )
