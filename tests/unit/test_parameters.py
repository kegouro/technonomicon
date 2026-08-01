from __future__ import annotations

import pytest

from pharos_technikon.enums import ParameterKind
from pharos_technikon.errors import UnsafeParameterError
from pharos_technikon.models import RecipeParameter
from pharos_technikon.rendering.parameters import ParameterResolver


def test_identifier_injection_rejected() -> None:
    parameter = RecipeParameter(
        name="function_name",
        kind=ParameterKind.IDENTIFIER,
        description="Function name",
    )
    with pytest.raises(UnsafeParameterError):
        ParameterResolver()._validate(parameter.kind, "x; import os", ())


def test_non_finite_number_rejected() -> None:
    with pytest.raises(UnsafeParameterError):
        ParameterResolver()._validate(ParameterKind.FLOAT, float("nan"), ())
