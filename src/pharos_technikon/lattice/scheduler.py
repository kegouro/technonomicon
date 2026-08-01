from __future__ import annotations

from .models import BudgetTier, LatticeDecision
from .praxis_ir import PraxisIR


class AdaptiveScheduler:
    def decide(self, ir: PraxisIR, compatible_recipes_count: int = 1) -> LatticeDecision:
        requested = ir.budget

        if requested in (BudgetTier.B2, BudgetTier.B5, BudgetTier.B6):
            return LatticeDecision(
                selected_tier=requested,
                reason="MODEL_REQUIRED",
                reason_codes=("MODEL_REQUIRED", f"TIER_{requested.value}_NEEDS_MODEL"),
                compatible_recipe_count=compatible_recipes_count,
                estimated_context_tokens=0,
                model_required=True,
                details={"requested_budget": requested.value},
            )

        if requested == BudgetTier.B0:
            return LatticeDecision(
                selected_tier=BudgetTier.B0,
                reason="exact deterministic resolution requested",
                reason_codes=("B0_EXACT_DETERMINISTIC",),
                compatible_recipe_count=compatible_recipes_count,
                estimated_context_tokens=150,
                model_required=False,
            )

        if requested == BudgetTier.B4 or ir.parameter_alternatives:
            return LatticeDecision(
                selected_tier=BudgetTier.B4,
                reason="procedural speculation over parameter alternatives",
                reason_codes=("B4_PROCEDURAL_SPECULATION",),
                compatible_recipe_count=compatible_recipes_count,
                unresolved_parameter_count=len(ir.parameter_alternatives),
                estimated_context_tokens=600,
                model_required=False,
            )

        if requested == BudgetTier.B3:
            return LatticeDecision(
                selected_tier=BudgetTier.B3,
                reason="progressive hydration L1/L2/L3 requested",
                reason_codes=("B3_PROGRESSIVE_HYDRATION",),
                compatible_recipe_count=compatible_recipes_count,
                estimated_context_tokens=400,
                model_required=False,
            )

        # Default B1
        return LatticeDecision(
            selected_tier=BudgetTier.B1,
            reason="lexical retrieval and trusted Aporia memory",
            reason_codes=("B1_CONTEXTUAL_MEMORY",),
            compatible_recipe_count=compatible_recipes_count,
            estimated_context_tokens=250,
            model_required=False,
        )
