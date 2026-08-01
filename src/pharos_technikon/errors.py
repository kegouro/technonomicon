class ProceduralMemoryError(Exception):
    """Base exception for typed procedural-memory failures."""


class ManifestError(ProceduralMemoryError):
    pass


class RegistryError(ProceduralMemoryError):
    pass


class RecipeNotFoundError(ProceduralMemoryError):
    pass


class UnsafeParameterError(ProceduralMemoryError):
    pass


class MissingParameterError(ProceduralMemoryError):
    pass


class WorkspaceBoundaryError(ProceduralMemoryError):
    pass


class StalePlanError(ProceduralMemoryError):
    pass


class SymbolConflictError(ProceduralMemoryError):
    pass


class VerificationError(ProceduralMemoryError):
    pass


class LanguageApplicationUnsupportedError(ProceduralMemoryError):
    """Raised when structural application is requested for non-Python target files."""

    pass
