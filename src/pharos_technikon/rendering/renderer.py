from __future__ import annotations

import re
from typing import Any

from ..enums import ParameterKind
from ..errors import UnsafeParameterError
from ..models import ResolvedParameters

_PLACEHOLDER = re.compile(r"{{\s*([a-z][a-z0-9_]*)\s*}}")
_RAW_KINDS = {
    ParameterKind.IDENTIFIER,
    ParameterKind.DOTTED_NAME,
    ParameterKind.IMPORT_PATH,
    ParameterKind.EXCEPTION_TYPE,
    ParameterKind.EXISTING_SYMBOL_REFERENCE,
    ParameterKind.PYTHON_TYPE_EXPRESSION,
    ParameterKind.SHAPE_EXPRESSION,
}


class RestrictedRenderer:
    def render(self, template: str, parameters: ResolvedParameters) -> str:
        values = {parameter.name: parameter for parameter in parameters.parameters}
        names = set(_PLACEHOLDER.findall(template))
        undeclared = names - set(values)
        if undeclared:
            raise UnsafeParameterError(
                f"template references unresolved placeholders: {', '.join(sorted(undeclared))}"
            )

        def replace(match: re.Match[str]) -> str:
            parameter = values[match.group(1)]
            return self._serialize(parameter.kind, parameter.value)

        rendered = _PLACEHOLDER.sub(replace, template)
        if _PLACEHOLDER.search(rendered):
            raise UnsafeParameterError("unresolved placeholders remain")
        return rendered.rstrip() + "\n"

    @staticmethod
    def _serialize(kind: ParameterKind, value: Any) -> str:
        if kind in _RAW_KINDS:
            return str(value)
        if kind in {
            ParameterKind.INTEGER,
            ParameterKind.NON_NEGATIVE_INTEGER,
            ParameterKind.POSITIVE_INTEGER,
            ParameterKind.AXIS,
            ParameterKind.FLOAT,
            ParameterKind.NON_NEGATIVE_FLOAT,
            ParameterKind.LITERAL_NUMBER,
        }:
            return repr(value)
        if kind is ParameterKind.BOOLEAN:
            return "True" if value else "False"
        if kind in {ParameterKind.ENUM, ParameterKind.LITERAL_STRING, ParameterKind.PATH_RELATIVE}:
            return repr(value)
        raise UnsafeParameterError(f"cannot serialize parameter kind: {kind}")
