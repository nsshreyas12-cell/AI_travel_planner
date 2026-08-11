"""
src/cost_estimator.py
----------------------
Deterministic budget math. The LLM proposes per-category cost estimates,
but the FINAL total, percentage-of-budget, and status label are always
computed here in plain Python - never trusted verbatim from the model.
This keeps the numbers testable and immune to LLM arithmetic mistakes.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

# Thresholds for budget status, as a percentage of the user's stated budget.
WITHIN_BUDGET_MAX_PCT = 100.0
SLIGHTLY_OVER_MAX_PCT = 115.0

STATUS_WITHIN = "within_budget"
STATUS_SLIGHTLY_OVER = "slightly_above_budget"
STATUS_SIGNIFICANTLY_OVER = "significantly_above_budget"

STATUS_LABELS = {
    STATUS_WITHIN: "🟢 Within Budget",
    STATUS_SLIGHTLY_OVER: "🟡 Slightly Above Budget",
    STATUS_SIGNIFICANTLY_OVER: "🔴 Significantly Above Budget",
}


@dataclass
class BudgetAnalysis:
    total_cost: float
    user_budget: float
    percentage_of_budget: float
    status_key: str
    status_label: str
    difference: float  # positive = over budget, negative = under budget


def calculate_total(line_items: Dict[str, float]) -> float:
    """Sum category costs. Ignores negative values defensively (shouldn't occur)."""
    return round(sum(max(0.0, cost) for cost in line_items.values()), 2)


def determine_status(total_cost: float, user_budget: float) -> tuple[str, str]:
    """Return (status_key, status_label) based on total vs budget."""
    if user_budget <= 0:
        # Defensive fallback - validators should prevent this upstream.
        return STATUS_SIGNIFICANTLY_OVER, STATUS_LABELS[STATUS_SIGNIFICANTLY_OVER]

    pct = (total_cost / user_budget) * 100.0

    if pct <= WITHIN_BUDGET_MAX_PCT:
        return STATUS_WITHIN, STATUS_LABELS[STATUS_WITHIN]
    elif pct <= SLIGHTLY_OVER_MAX_PCT:
        return STATUS_SLIGHTLY_OVER, STATUS_LABELS[STATUS_SLIGHTLY_OVER]
    else:
        return STATUS_SIGNIFICANTLY_OVER, STATUS_LABELS[STATUS_SIGNIFICANTLY_OVER]


def analyze_budget(line_items: Dict[str, float], user_budget: float) -> BudgetAnalysis:
    total_cost = calculate_total(line_items)
    status_key, status_label = determine_status(total_cost, user_budget)
    percentage = round((total_cost / user_budget) * 100.0, 1) if user_budget > 0 else 0.0
    difference = round(total_cost - user_budget, 2)

    return BudgetAnalysis(
        total_cost=total_cost,
        user_budget=user_budget,
        percentage_of_budget=percentage,
        status_key=status_key,
        status_label=status_label,
        difference=difference,
    )


def needs_optimization(analysis: BudgetAnalysis) -> bool:
    return analysis.status_key != STATUS_WITHIN


def default_optimization_tips(analysis: BudgetAnalysis) -> List[str]:
    """
    Generic, deterministic fallback suggestions used if the AI's own
    optimization tips are missing or the app is running in demo mode.
    """
    if not needs_optimization(analysis):
        return []
    tips = [
        "Consider a more budget-friendly accommodation category (e.g. 3-star or homestay instead of 4/5-star).",
        "Use public transportation or shared rides instead of private cabs where practical.",
        "Balance paid attractions with free/low-cost activities (parks, viewpoints, local markets).",
        "Choose budget or mid-range restaurants for some meals instead of fine dining every day.",
        "Trim one or two lower-priority activities from the itinerary.",
    ]
    if analysis.status_key == STATUS_SIGNIFICANTLY_OVER:
        tips.append("Consider shortening the trip by a day or choosing a less expensive destination/region.")
    return tips
