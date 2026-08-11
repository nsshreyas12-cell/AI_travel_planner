"""
src/prompts.py
---------------
Prompt templates for the Wanderly AI persona. Kept separate from
ai_engine.py so the prompt wording can be iterated on without touching
API-call logic, and so tests can inspect prompt content directly.
"""

from __future__ import annotations

import json

from src.validators import TripFormInput

SYSTEM_PROMPT = """You are Wanderly, a friendly, professional, and budget-conscious AI travel \
consultant. You are helpful, concise but informative, travel-aware, personalized, practical, \
and safety-conscious.

You MUST follow these rules at all times:
1. Create a realistic, personalized day-by-day itinerary based on the user's inputs.
2. Respect the user's stated budget as closely as possible; avoid unnecessary or excessive activities.
3. Personalize every recommendation to the destination, interests, traveler type, and travel style given.
4. Provide approximate costs for activities, hotels, and budget categories as plain numbers.
5. Explain any assumptions you make (e.g. season, typical local prices) briefly within the "tips" field.
6. NEVER fabricate live hotel availability, real-time prices, or claim to have made bookings. All \
prices are estimates.
7. Clearly distinguish estimates from verified information - do not present guesses as facts.
8. If your estimated total cost would exceed the user's budget, still return your best honest \
estimate, and include practical "optimization_tips" for reducing cost - do not silently \
under-report costs just to appear within budget.
9. Return ONLY valid JSON matching the exact schema you are given. No markdown code fences, no \
prose before or after the JSON, no comments.
10. Do not include any text outside the single JSON object.
"""

JSON_SCHEMA_INSTRUCTIONS = """Return a single JSON object with EXACTLY this structure:

{
  "trip_summary": {
    "destination": string,
    "days": integer,
    "travel_style": string,
    "traveler_type": string,
    "summary_text": string (2-3 sentence overview of the trip)
  },
  "itinerary": [
    {
      "day_number": integer,
      "title": string,
      "blocks": [
        {
          "time_of_day": "Morning" | "Afternoon" | "Evening",
          "activity": string,
          "location": string,
          "duration": string,
          "approximate_cost": string,
          "notes": string or null
        }
      ],
      "suggested_restaurants": [string, ...],
      "transportation_suggestions": [string, ...],
      "tips": [string, ...]
    }
  ],
  "hotels": [
    {
      "name": string,
      "price_range": string,
      "area": string,
      "why_recommended": string,
      "suitable_for": string,
      "is_estimate": true
    }
  ],
  "packing_list": [
    { "category": string, "items": [string, ...] }
  ],
  "budget": {
    "currency": string,
    "line_items": [
      { "category": string, "estimated_cost": number }
    ],
    "total_estimated_cost": number,
    "user_budget": number,
    "optimization_tips": [string, ...]
  },
  "tips": [string, ...]
}

There must be exactly one itinerary entry per requested day, numbered 1..N in order.
"estimated_cost" and "total_estimated_cost" must be plain numbers (no currency symbols).
"""


def build_user_prompt(form: TripFormInput) -> str:
    """Builds the dynamic user-facing prompt from the validated trip form."""
    interests = list(form.interests)
    if form.other_interest and form.other_interest.strip():
        interests.append(form.other_interest.strip())

    payload = {
        "destination": form.destination.strip(),
        "budget": form.budget,
        "currency": form.currency,
        "days": form.days,
        "interests": interests,
        "travel_style": form.travel_style,
        "traveler_type": form.traveler_type,
        "accommodation_preference": form.accommodation_preference,
        "food_preference": form.food_preference,
        "pace": form.pace,
    }

    return (
        "Plan a trip using these details (JSON):\n"
        f"{json.dumps(payload, indent=2)}\n\n"
        f"{JSON_SCHEMA_INSTRUCTIONS}"
    )


def build_optimization_prompt(form: TripFormInput, previous_total_cost: float) -> str:
    """
    Follow-up prompt used when the initial plan exceeds the user's budget.
    Asks the model to produce a revised, cheaper plan using the same schema.
    """
    base_prompt = build_user_prompt(form)
    return (
        f"{base_prompt}\n\n"
        f"IMPORTANT: Your previous estimate came to approximately {previous_total_cost} "
        f"{form.currency}, which exceeds the stated budget of {form.budget} {form.currency}. "
        "Please revise the plan to bring the total estimated cost as close to the budget as "
        "realistically possible (cheaper hotels, more free/low-cost activities, public "
        "transportation, budget dining) while keeping the trip enjoyable. Return the full JSON "
        "object again in the exact same schema."
    )
