"""
src/travel_planner.py
----------------------
Orchestrates the full pipeline: validate input -> generate AI plan ->
independently re-verify budget math in code -> optionally trigger a
budget-optimization follow-up -> return the final plan + analysis.

app.py should only ever talk to this module, not to ai_engine/cost_estimator
directly - keeps UI code thin and business logic testable in isolation.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from src import ai_engine
from src.cost_estimator import BudgetAnalysis, analyze_budget, needs_optimization
from src.models import TravelPlan
from src.validators import TripFormInput, ValidationResult, validate_trip_form


class TravelPlannerError(Exception):
    """Raised when the form fails validation before any AI call is made."""

    def __init__(self, validation_result: ValidationResult):
        self.validation_result = validation_result
        super().__init__("; ".join(validation_result.errors))


@dataclass
class PlanResult:
    plan: TravelPlan
    budget_analysis: BudgetAnalysis
    was_optimized: bool


def _reconcile_budget(plan: TravelPlan) -> BudgetAnalysis:
    """Recompute totals/status from the plan's line items - never trust the LLM's own math."""
    line_items = {item.category: item.estimated_cost for item in plan.budget.line_items}
    analysis = analyze_budget(line_items, plan.budget.user_budget)

    # Overwrite the AI-provided totals/status with the verified, code-computed values.
    plan.budget.total_estimated_cost = analysis.total_cost
    plan.budget.budget_status = analysis.status_label
    plan.budget.percentage_of_budget = analysis.percentage_of_budget

    return analysis


def generate_plan(form: TripFormInput, auto_optimize: bool = True) -> PlanResult:
    """
    Full pipeline entry point used by the Streamlit UI.

    Raises:
        TravelPlannerError: if input validation fails.
        ai_engine.AIEngineError (or subclass): if the AI call fails.
    """
    validation = validate_trip_form(form)
    if not validation.is_valid:
        raise TravelPlannerError(validation)

    plan = ai_engine.generate_travel_plan(form)
    analysis = _reconcile_budget(plan)

    was_optimized = False
    if auto_optimize and needs_optimization(analysis):
        try:
            optimized_plan = ai_engine.optimize_travel_plan(form, previous_total_cost=analysis.total_cost)
            optimized_analysis = _reconcile_budget(optimized_plan)
            # Only use the optimized plan if it's actually better (lower total cost).
            if optimized_analysis.total_cost < analysis.total_cost:
                plan = optimized_plan
                analysis = optimized_analysis
                was_optimized = True
        except ai_engine.AIEngineError:
            # Optimization is best-effort; fall back silently to the original plan
            # with its (already generated) optimization_tips for the user to read.
            pass

    return PlanResult(plan=plan, budget_analysis=analysis, was_optimized=was_optimized)
