from __future__ import annotations

import ast
import keyword
import math
import re
from pathlib import Path
from typing import Any, Literal

from ..enums import ParameterKind
from ..errors import MissingParameterError, UnsafeParameterError
from ..models import RecipeManifest, ResolvedParameter, ResolvedParameters

_DOTTED = re.compile(r"^[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*$")
_SHAPE = re.compile(r"^[A-Za-z0-9_(), *.+-]+$")


class ParameterResolver:
    def resolve(self, manifest: RecipeManifest, supplied: dict[str, Any]) -> ResolvedParameters:
        declared = {parameter.name: parameter for parameter in manifest.parameters}
        extra = sorted(set(supplied) - set(declared))
        if extra:
            raise UnsafeParameterError(f"undeclared parameters: {', '.join(extra)}")

        resolved: list[ResolvedParameter] = []
        missing: list[str] = []
        for parameter in manifest.parameters:
            src_type: Literal["user", "recipe_default", "repository_inference", "resolver"]
            if parameter.name in supplied:
                value = supplied[parameter.name]
                src_type = "user"
            elif parameter.default is not None:
                value = parameter.default
                src_type = "recipe_default"
            elif parameter.required:
                missing.append(parameter.name)
                continue
            else:
                value = None
                src_type = "recipe_default"
            validated = self._validate(parameter.kind, value, parameter.enum_values)
            if isinstance(validated, (int, float)) and not isinstance(validated, bool):
                if parameter.minimum is not None and validated < parameter.minimum:
                    raise UnsafeParameterError(f"{parameter.name} is below minimum")
                if parameter.maximum is not None and validated > parameter.maximum:
                    raise UnsafeParameterError(f"{parameter.name} exceeds maximum")
            resolved.append(
                ResolvedParameter(
                    name=parameter.name,
                    kind=parameter.kind,
                    source=src_type,
                    value=validated,
                    validated=True,
                )
            )
        if missing:
            raise MissingParameterError(f"missing required parameters: {', '.join(missing)}")
        return ResolvedParameters(
            recipe_id=manifest.id,
            recipe_version=manifest.version,
            parameters=tuple(resolved),
        )

    def _validate(self, kind: ParameterKind, value: Any, enum_values: tuple[str, ...]) -> Any:
        if kind is ParameterKind.IDENTIFIER:
            if not isinstance(value, str) or not value.isidentifier() or keyword.iskeyword(value):
                raise UnsafeParameterError(f"invalid Python identifier: {value!r}")
            return value
        if kind in {
            ParameterKind.DOTTED_NAME,
            ParameterKind.IMPORT_PATH,
            ParameterKind.EXCEPTION_TYPE,
            ParameterKind.EXISTING_SYMBOL_REFERENCE,
        }:
            if not isinstance(value, str) or not _DOTTED.fullmatch(value):
                raise UnsafeParameterError(f"invalid dotted name: {value!r}")
            return value
        if kind in {ParameterKind.INTEGER, ParameterKind.AXIS}:
            if isinstance(value, bool) or not isinstance(value, int):
                raise UnsafeParameterError(f"expected integer, got {value!r}")
            return value
        if kind is ParameterKind.NON_NEGATIVE_INTEGER:
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise UnsafeParameterError(f"expected non-negative integer, got {value!r}")
            return value
        if kind is ParameterKind.POSITIVE_INTEGER:
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise UnsafeParameterError(f"expected positive integer, got {value!r}")
            return value
        if kind in {
            ParameterKind.FLOAT,
            ParameterKind.NON_NEGATIVE_FLOAT,
            ParameterKind.LITERAL_NUMBER,
        }:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise UnsafeParameterError(f"expected finite number, got {value!r}")
            number = float(value)
            if not math.isfinite(number):
                raise UnsafeParameterError("non-finite numeric parameters are forbidden")
            if kind is ParameterKind.NON_NEGATIVE_FLOAT and number < 0:
                raise UnsafeParameterError("expected non-negative float")
            return value
        if kind is ParameterKind.BOOLEAN:
            if not isinstance(value, bool):
                raise UnsafeParameterError(f"expected boolean, got {value!r}")
            return value
        if kind is ParameterKind.ENUM:
            if not isinstance(value, str) or value not in enum_values:
                raise UnsafeParameterError(f"value {value!r} is not in enum {enum_values}")
            return value
        if kind is ParameterKind.LITERAL_STRING:
            if not isinstance(value, str):
                raise UnsafeParameterError("expected string")
            return value
        if kind is ParameterKind.PATH_RELATIVE:
            if not isinstance(value, str):
                raise UnsafeParameterError("expected relative path string")
            path = Path(value)
            if path.is_absolute() or ".." in path.parts:
                raise UnsafeParameterError("path parameter must remain relative")
            return value
        if kind is ParameterKind.PYTHON_TYPE_EXPRESSION:
            if not isinstance(value, str):
                raise UnsafeParameterError("expected type expression string")
            try:
                node = ast.parse(value, mode="eval")
            except SyntaxError as exc:
                raise UnsafeParameterError("invalid Python type expression") from exc
            allowed = (
                ast.Expression,
                ast.Name,
                ast.Attribute,
                ast.Subscript,
                ast.Tuple,
                ast.BinOp,
                ast.BitOr,
                ast.Load,
                ast.Constant,
            )
            if any(not isinstance(child, allowed) for child in ast.walk(node)):
                raise UnsafeParameterError("unsupported nodes in type expression")
            return value
        if kind is ParameterKind.SHAPE_EXPRESSION:
            if not isinstance(value, str) or not _SHAPE.fullmatch(value):
                raise UnsafeParameterError("invalid shape expression")
            return value
        raise UnsafeParameterError(f"unsupported parameter kind: {kind}")
