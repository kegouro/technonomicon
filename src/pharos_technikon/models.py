from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .enums import (
    ApplyStatus,
    HydrationLevel,
    ParameterKind,
    RecipeStatus,
    ResolutionStatus,
    RiskLevel,
    TrustLevel,
    VerificationStatus,
)


class FrozenModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class RecipeParameter(FrozenModel):
    name: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    kind: ParameterKind
    description: str = Field(min_length=1)
    required: bool = True
    default: Any | None = None
    enum_values: tuple[str, ...] = ()
    minimum: float | None = None
    maximum: float | None = None
    infer_from_repository: bool = False

    @model_validator(mode="after")
    def validate_parameter(self) -> RecipeParameter:
        if self.kind is ParameterKind.ENUM and not self.enum_values:
            raise ValueError("enum parameters require enum_values")
        if self.minimum is not None and self.maximum is not None and self.minimum > self.maximum:
            raise ValueError("minimum cannot exceed maximum")
        if self.required and self.default is not None:
            # Required means the caller must provide the value; a default would be ambiguous.
            raise ValueError("required parameters cannot define a default")
        return self


class CompatibilitySpec(FrozenModel):
    languages: tuple[str, ...] = ("python",)
    python: str | None = None
    dependencies: dict[str, str] = Field(default_factory=dict)
    operating_systems: tuple[str, ...] = ()
    repositories: tuple[str, ...] = ()
    forbidden_repositories: tuple[str, ...] = ()


class ContractSpec(FrozenModel):
    preconditions: tuple[str, ...] = ()
    postconditions: tuple[str, ...] = ()
    invariants: tuple[str, ...] = ()
    side_effects: tuple[str, ...] = ()
    exceptions: tuple[str, ...] = ()
    mutation_policy: Literal["none", "explicit", "unknown"] = "none"
    numerical_notes: tuple[str, ...] = ()
    complexity_notes: tuple[str, ...] = ()


class VerificationSpec(FrozenModel):
    parse_required: bool = True
    formatter: str | None = None
    linters: tuple[str, ...] = ()
    typecheckers: tuple[str, ...] = ()
    focused_tests: tuple[str, ...] = ()
    repository_tests: tuple[str, ...] = ()
    custom_validators: tuple[str, ...] = ()


class ProvenanceSpec(FrozenModel):
    source_type: Literal[
        "human_authored",
        "repository_extracted",
        "agent_generated",
        "imported",
    ]
    source_uri: str | None = None
    source_commit: str | None = None
    source_symbol: str | None = None
    author: str | None = None
    license: str = Field(min_length=1)
    created_at: str = Field(min_length=1)
    reviewed_by: tuple[str, ...] = ()


class RecipeRelationship(FrozenModel):
    relation: Literal[
        "depends_on",
        "composes_with",
        "conflicts_with",
        "supersedes",
        "specializes",
        "alternative_to",
        "tested_with",
    ]
    target_recipe_id: str
    constraint: str | None = None


class ApplicationSpec(FrozenModel):
    operation: Literal["insert_module_members", "create_file"] = "insert_module_members"
    required_imports: tuple[str, ...] = ()
    primary_symbol_parameter: str | None = None


class RecipeManifest(FrozenModel):
    schema_version: str
    id: str = Field(pattern=r"^[a-z][a-z0-9_.-]+$")
    version: str = Field(pattern=r"^\d+\.\d+\.\d+(?:[a-zA-Z0-9.-]+)?$")
    status: RecipeStatus
    title: str = Field(min_length=1)
    purpose: str = Field(min_length=1)
    description: str = Field(min_length=1)
    language: str
    domain: tuple[str, ...] = ()
    aliases: tuple[str, ...] = ()
    intents: tuple[str, ...] = ()
    keywords: tuple[str, ...] = ()
    parameters: tuple[RecipeParameter, ...] = ()
    compatibility: CompatibilitySpec
    contract: ContractSpec
    verification: VerificationSpec
    provenance: ProvenanceSpec
    application: ApplicationSpec
    relationships: tuple[RecipeRelationship, ...] = ()
    payload_path: str
    card_path: str = "card.md"
    contract_path: str = "contract.md"
    examples_path: str | None = "examples.md"
    payload_sha256: str = "AUTO"
    manifest_sha256: str = "AUTO"
    trust_level: TrustLevel
    risk_level: RiskLevel

    @model_validator(mode="after")
    def validate_uniqueness(self) -> RecipeManifest:
        names = [parameter.name for parameter in self.parameters]
        if len(names) != len(set(names)):
            raise ValueError("parameter names must be unique")
        aliases = [alias.casefold() for alias in self.aliases]
        if len(aliases) != len(set(aliases)):
            raise ValueError("aliases must be unique case-insensitively")
        if (
            self.application.primary_symbol_parameter
            and self.application.primary_symbol_parameter not in names
        ):
            raise ValueError("primary_symbol_parameter must reference a declared parameter")
        return self


class CompiledRecipe(FrozenModel):
    manifest: RecipeManifest
    package_path: str
    payload_sha256: str
    manifest_sha256: str
    registry_content: str


class IntentSpec(FrozenModel):
    request_id: str
    action: Literal["search", "inspect", "plan", "apply", "validate", "propose_candidate"]
    recipe_hint: str | None = None
    purpose: str = Field(min_length=1)
    language: str = "python"
    target_path: str | None = None
    target_symbol: str | None = None
    repository_id: str | None = None
    required_behavior: tuple[str, ...] = ()
    forbidden_behavior: tuple[str, ...] = ()
    user_parameters: dict[str, Any] = Field(default_factory=dict)
    mutation_allowed: bool = False
    network_allowed: bool = False
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)


class RecipeCard(FrozenModel):
    recipe_id: str
    version: str
    title: str
    purpose: str
    aliases: tuple[str, ...]
    intents: tuple[str, ...]
    language: str
    domain: tuple[str, ...]
    parameter_names: tuple[str, ...]
    status: RecipeStatus
    trust_level: TrustLevel
    risk_level: RiskLevel


class SearchHit(FrozenModel):
    recipe_id: str
    version: str
    score: float = Field(ge=0.0, le=1.0)
    matched_by: tuple[str, ...]
    hard_compatible: bool
    card: RecipeCard


class SearchResponse(FrozenModel):
    status: ResolutionStatus
    query: str
    hits: tuple[SearchHit, ...]
    reason: str | None = None


class EvidenceItem(FrozenModel):
    id: str
    kind: str
    content: str
    source: str
    exact: bool
    priority: int
    estimated_tokens: int


class RecipeContextBundle(FrozenModel):
    recipe_id: str
    version: str
    levels: tuple[HydrationLevel, ...]
    evidence: tuple[EvidenceItem, ...]
    omitted: tuple[str, ...]
    estimated_tokens: int
    registry_hash: str


class ResolvedParameter(FrozenModel):
    name: str
    kind: ParameterKind
    source: Literal["user", "recipe_default", "repository_inference", "resolver"]
    value: Any
    validated: bool


class ResolvedParameters(FrozenModel):
    recipe_id: str
    recipe_version: str
    parameters: tuple[ResolvedParameter, ...]
    unresolved: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, Any]:
        return {parameter.name: parameter.value for parameter in self.parameters}


class ApplicationPlan(FrozenModel):
    plan_id: str
    request_id: str
    recipe_id: str
    recipe_version: str
    workspace: str
    target_path: str
    operation: Literal["insert_module_members", "create_file"]
    resolved_parameters: ResolvedParameters
    rendered_payload: str
    required_imports: tuple[str, ...]
    expected_symbols: tuple[str, ...]
    preconditions: tuple[str, ...]
    validation_commands: tuple[tuple[str, ...], ...] = ()
    risk_level: RiskLevel
    confidence: float = Field(ge=0.0, le=1.0)
    registry_hash: str
    target_file_sha256_before: str | None
    profile_sha256: str | None = None


class VerificationRecord(FrozenModel):
    stage: str
    status: VerificationStatus
    reason: str | None = None
    duration_ms: float = Field(ge=0.0)
    evidence: str | None = None


class VerificationReport(FrozenModel):
    status: ApplyStatus
    records: tuple[VerificationRecord, ...]
    target_path: str
    changed: bool
    diff: str
    target_sha256_after: str | None = None
