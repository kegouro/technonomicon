from __future__ import annotations

import json
from pathlib import Path

from pharos_technikon.aporia import CommandEvent, ErrorProfile, EvidenceCrystal
from pharos_technikon.lattice import PraxisIR
from pharos_technikon.models import (
    ApplicationPlan,
    IntentSpec,
    RecipeContextBundle,
    RecipeManifest,
    VerificationReport,
)
from pharos_technikon.repository import RepositoryProfile
from pharos_technikon.tools.protocol import (
    RecipeApplyRequest,
    RecipeInspectRequest,
    RecipePlanRequest,
    RecipeSearchRequest,
    ToolResult,
)

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "schemas"
SCHEMAS.mkdir(exist_ok=True)

models = {
    "recipe-manifest.schema.json": RecipeManifest,
    "intent.schema.json": IntentSpec,
    "application-plan.schema.json": ApplicationPlan,
    "recipe-context-bundle.schema.json": RecipeContextBundle,
    "verification-report.schema.json": VerificationReport,
    "repository-profile.schema.json": RepositoryProfile,
    "command-event.schema.json": CommandEvent,
    "error-profile.schema.json": ErrorProfile,
    "evidence-crystal.schema.json": EvidenceCrystal,
    "praxis-ir.schema.json": PraxisIR,
    "recipe-search-request.schema.json": RecipeSearchRequest,
    "recipe-inspect-request.schema.json": RecipeInspectRequest,
    "recipe-plan-request.schema.json": RecipePlanRequest,
    "recipe-apply-request.schema.json": RecipeApplyRequest,
    "tool-result.schema.json": ToolResult,
}
for filename, model in models.items():
    (SCHEMAS / filename).write_text(
        json.dumps(model.model_json_schema(), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
