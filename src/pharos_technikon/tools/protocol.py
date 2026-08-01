from __future__ import annotations

from typing import Any, Generic, Literal, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class ToolModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class RecipeSearchRequest(ToolModel):
    query: str = Field(min_length=1)
    language: str = "python"
    repository_id: str | None = None
    max_results: int = Field(default=5, ge=1, le=20)


class RecipeInspectRequest(ToolModel):
    recipe_id: str
    levels: tuple[Literal["L0", "L1", "L2", "L3"], ...] = ("L0",)
    token_budget: int = Field(default=4096, ge=128, le=65536)


class RecipePlanRequest(ToolModel):
    recipe_id: str
    workspace: str
    target_path: str
    parameters: dict[str, Any] = Field(default_factory=dict)


class RecipeApplyRequest(ToolModel):
    plan_path: str
    dry_run: bool = True


class ToolError(ToolModel):
    code: str
    message: str
    evidence: tuple[str, ...] = ()


class ToolResult(ToolModel, Generic[T]):
    status: Literal["ok", "error", "blocked"]
    data: T | None = None
    error: ToolError | None = None
