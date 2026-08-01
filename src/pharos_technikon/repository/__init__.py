"""Repository awareness and profiling subsystem for Pharos Technikon."""

from .configuration import ConfigurationResult, detect_configuration
from .conventions import detect_import_conventions
from .dependencies import extract_dependencies
from .generated import DEFAULT_GENERATED_PATTERNS, GeneratedFileDetector
from .languages import (
    LanguageCertainty,
    LanguageDetector,
    LanguageEvidence,
    LanguageInventory,
    LanguageInventoryEntry,
    TaskLanguageResolution,
)
from .models import (
    DependencySpec,
    ImportConventions,
    RepositoryProfile,
    SymbolLocation,
)
from .profiler import RepositoryProfiler
from .symbols import SymbolIndex

__all__ = [
    "DEFAULT_GENERATED_PATTERNS",
    "ConfigurationResult",
    "DependencySpec",
    "GeneratedFileDetector",
    "ImportConventions",
    "LanguageCertainty",
    "LanguageDetector",
    "LanguageEvidence",
    "LanguageInventory",
    "LanguageInventoryEntry",
    "RepositoryProfile",
    "RepositoryProfiler",
    "SymbolIndex",
    "SymbolLocation",
    "TaskLanguageResolution",
    "detect_configuration",
    "detect_import_conventions",
    "extract_dependencies",
]
