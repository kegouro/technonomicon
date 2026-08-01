from __future__ import annotations

import pytest
from pydantic import ValidationError

from pharos_technikon.enums import ParameterKind
from pharos_technikon.models import RecipeParameter


def test_models_forbid_extra_fields() -> None:
    with pytest.raises(ValidationError):
        RecipeParameter(
            name="value",
            kind=ParameterKind.INTEGER,
            description="A value",
            unexpected=True,
        )


def test_required_parameter_cannot_define_default() -> None:
    with pytest.raises(ValidationError):
        RecipeParameter(
            name="value",
            kind=ParameterKind.INTEGER,
            description="A value",
            required=True,
            default=1,
        )
