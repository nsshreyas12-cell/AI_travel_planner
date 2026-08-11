"""
utils/helpers.py
-----------------
Small shared helpers for Streamlit session-state management. Kept
separate from formatting.py since these are UI/session concerns rather
than pure presentation logic.
"""

from __future__ import annotations

from typing import Any

SESSION_PLAN_KEY = "tripgenie_plan_result"
SESSION_FORM_KEY = "tripgenie_last_form"
SESSION_ERROR_KEY = "tripgenie_last_error"


def make_plan_cache_key(form: Any) -> str:
    """
    Builds a stable string key representing a form's contents, used to
    avoid regenerating an identical plan (and re-spending API calls)
    when the user hasn't actually changed any inputs.
    """
    interests_key = ",".join(sorted(form.interests)) if form.interests else ""
    return (
        f"{form.destination.strip().lower()}|{form.budget}|{form.currency}|{form.days}|"
        f"{interests_key}|{form.other_interest.strip().lower()}|{form.travel_style}|"
        f"{form.traveler_type}|{form.accommodation_preference}|{form.food_preference}|{form.pace}"
    )
