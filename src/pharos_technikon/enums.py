from __future__ import annotations

from enum import StrEnum


class RecipeStatus(StrEnum):
    DRAFT = "DRAFT"
    CANDIDATE = "CANDIDATE"
    SYNTAX_VERIFIED = "SYNTAX_VERIFIED"
    UNIT_VERIFIED = "UNIT_VERIFIED"
    REPOSITORY_VERIFIED = "REPOSITORY_VERIFIED"
    PRODUCTION = "PRODUCTION"
    DEPRECATED = "DEPRECATED"
    QUARANTINED = "QUARANTINED"
    REJECTED = "REJECTED"


class TrustLevel(StrEnum):
    UNVERIFIED = "UNVERIFIED"
    SYNTAX_VERIFIED = "SYNTAX_VERIFIED"
    UNIT_VERIFIED = "UNIT_VERIFIED"
    REPOSITORY_VERIFIED = "REPOSITORY_VERIFIED"
    PRODUCTION = "PRODUCTION"


class RiskLevel(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class ParameterKind(StrEnum):
    IDENTIFIER = "identifier"
    DOTTED_NAME = "dotted_name"
    INTEGER = "integer"
    NON_NEGATIVE_INTEGER = "non_negative_integer"
    POSITIVE_INTEGER = "positive_integer"
    FLOAT = "float"
    NON_NEGATIVE_FLOAT = "non_negative_float"
    BOOLEAN = "boolean"
    ENUM = "enum"
    LITERAL_STRING = "literal_string"
    LITERAL_NUMBER = "literal_number"
    PATH_RELATIVE = "path_relative"
    PYTHON_TYPE_EXPRESSION = "python_type_expression"
    EXISTING_SYMBOL_REFERENCE = "existing_symbol_reference"
    IMPORT_PATH = "import_path"
    AXIS = "axis"
    SHAPE_EXPRESSION = "shape_expression"
    EXCEPTION_TYPE = "exception_type"


class HydrationLevel(StrEnum):
    L0 = "L0"
    L1 = "L1"
    L2 = "L2"
    L3 = "L3"


class ResolutionStatus(StrEnum):
    OK = "OK"
    NO_MATCH = "NO_MATCH"
    AMBIGUOUS = "AMBIGUOUS"
    INCOMPATIBLE = "INCOMPATIBLE"
    MISSING_PARAMETER = "MISSING_PARAMETER"
    UNSAFE_PARAMETER = "UNSAFE_PARAMETER"


class ApplyStatus(StrEnum):
    DRY_RUN = "DRY_RUN"
    VERIFIED = "VERIFIED"
    NO_CHANGE = "NO_CHANGE"
    VALIDATION_FAILED = "VALIDATION_FAILED"
    TEST_FAILED = "TEST_FAILED"
    BLOCKED = "BLOCKED"
    ROLLED_BACK = "ROLLED_BACK"


class VerificationStatus(StrEnum):
    PASS = "pass"
    FAIL = "fail"
    SKIP = "skip"
    BLOCKED = "blocked"
