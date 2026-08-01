from __future__ import annotations

import json
from typing import Any

import yaml
from pydantic import Field

from ..models import FrozenModel
from .models import BudgetTier


class PraxisIR(FrozenModel):
    schema_version: str = "1.0.0"
    task_id: str
    intent: str
    workspace: str = "."
    target: dict[str, Any] = Field(default_factory=dict)
    target_files: tuple[str, ...] = ()
    constraints: dict[str, Any] = Field(default_factory=dict)
    required_evidence: tuple[str, ...] = ()
    parameter_alternatives: dict[str, tuple[Any, ...]] = Field(default_factory=dict)
    unresolved_decisions: tuple[str, ...] = ()
    budget: BudgetTier = BudgetTier.B1
    provenance: dict[str, str] = Field(default_factory=dict)

    @classmethod
    def from_yaml(cls, yaml_content: str) -> PraxisIR:
        data = yaml.safe_load(yaml_content)
        if not isinstance(data, dict):
            raise ValueError("YAML content must parse into a dictionary")
        return cls.model_validate(data)

    @classmethod
    def from_json(cls, json_content: str) -> PraxisIR:
        data = json.loads(json_content)
        if not isinstance(data, dict):
            raise ValueError("JSON content must parse into a dictionary")
        return cls.model_validate(data)
