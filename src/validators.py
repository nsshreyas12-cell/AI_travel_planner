"""
src/validators.py
------------------
Pure-Python input validation for the trip configuration form.
Deliberately has ZERO external dependencies so it can be unit tested
in any environment and imported safely even before Streamlit/pydantic
are installed.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

MIN_DAYS = 1
MAX_DAYS = 30
MIN_BUDGET = 1.0


@dataclass
class ValidationResult:
    is_valid: bool
    errors: List[str] = field(default_factory=list)

    def add_error(self, message: str) -> None:
        self.is_valid = False
        self.errors.append(message)


def validate_destination(destination: Optional[str]) -> ValidationResult:
    result = ValidationResult(is_valid=True)
    if destination is None or not destination.strip():
        result.add_error("Please enter a destination.")
    elif len(destination.strip()) < 2:
        result.add_error("Destination name looks too short - please check it.")
    return result


def validate_budget(budget: Optional[float]) -> ValidationResult:
    result = ValidationResult(is_valid=True)
    if budget is None:
        result.add_error("Please enter a budget.")
        return result
    try:
        budget_value = float(budget)
    except (TypeError, ValueError):
        result.add_error("Budget must be a number.")
        return result
    if budget_value <= 0:
        result.add_error("Budget must be greater than zero.")
    elif budget_value < MIN_BUDGET:
        result.add_error(f"Budget must be at least {MIN_BUDGET}.")
    return result


def validate_days(days: Optional[int]) -> ValidationResult:
    result = ValidationResult(is_valid=True)
    if days is None:
        result.add_error("Please enter the number of days.")
        return result
    try:
        days_value = int(days)
    except (TypeError, ValueError):
        result.add_error("Number of days must be a whole number.")
        return result
    if days_value < MIN_DAYS or days_value > MAX_DAYS:
        result.add_error(f"Number of days must be between {MIN_DAYS} and {MAX_DAYS}.")
    return result


def validate_interests(interests: Optional[List[str]], other_interest: Optional[str] = None) -> ValidationResult:
    result = ValidationResult(is_valid=True)
    has_selected = bool(interests) and len(interests) > 0
    has_custom = bool(other_interest) and bool(other_interest.strip())
    if not has_selected and not has_custom:
        result.add_error("Please select at least one interest (or describe a custom one).")
    return result


@dataclass
class TripFormInput:
    destination: str
    budget: float
    currency: str
    days: int
    interests: List[str]
    other_interest: str = ""
    travel_style: str = "Moderate"
    traveler_type: str = "Solo"
    accommodation_preference: str = "3-star"
    food_preference: str = "No preference"
    pace: str = "Balanced"


def validate_trip_form(form: TripFormInput) -> ValidationResult:
    """Aggregate validator: runs every field validator and merges the errors."""
    combined = ValidationResult(is_valid=True)

    for sub_result in (
        validate_destination(form.destination),
        validate_budget(form.budget),
        validate_days(form.days),
        validate_interests(form.interests, form.other_interest),
    ):
        if not sub_result.is_valid:
            combined.is_valid = False
            combined.errors.extend(sub_result.errors)

    return combined
