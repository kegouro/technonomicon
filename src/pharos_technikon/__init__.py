"""Public package for Pharos Technikon.

Technikon externalizes executable procedural knowledge so constrained local
agents can select known capabilities while deterministic components enforce
compatibility, application boundaries, and verification.
"""

from .models import (
    ApplicationPlan,
    IntentSpec,
    RecipeContextBundle,
    RecipeManifest,
    VerificationReport,
)

__all__ = [
    "ApplicationPlan",
    "IntentSpec",
    "RecipeContextBundle",
    "RecipeManifest",
    "VerificationReport",
]

__version__ = "0.1.0a5"
