"""
src/demo_data.py
-----------------
Deterministic, template-driven "demo mode" plan generator.

Used automatically when no API key is configured, so the app is always
runnable and demoable. Also reused by the test suite as a stand-in for
mocked AI responses, since it produces schema-valid TravelPlan objects
without any network access.

This is NOT meant to be as rich/personalized as a real LLM response -
it's an honest, clearly-labeled fallback.
"""

from __future__ import annotations

from src.cost_estimator import analyze_budget, default_optimization_tips
from src.models import (
    ActivityBlock,
    BudgetBreakdown,
    BudgetLineItem,
    HotelSuggestion,
    ItineraryDay,
    PackingCategory,
    TravelPlan,
    TripSummary,
)
from src.validators import TripFormInput

_TIME_SLOTS = ["Morning", "Afternoon", "Evening"]

# Rough category weight split used only for the demo/fallback budget estimate.
_CATEGORY_WEIGHTS = {
    "Transportation": 0.20,
    "Accommodation": 0.32,
    "Food": 0.20,
    "Activities": 0.18,
    "Shopping": 0.06,
    "Miscellaneous": 0.04,
}


def _build_itinerary(form: TripFormInput) -> list[ItineraryDay]:
    days = []
    interests = form.interests or ["sightseeing"]
    for day_num in range(1, form.days + 1):
        interest = interests[(day_num - 1) % len(interests)]
        blocks = [
            ActivityBlock(
                time_of_day=slot,
                activity=f"Explore {interest.lower()} spots in {form.destination}",
                location=f"{form.destination} - area {((day_num - 1) % 3) + 1}",
                duration="2-3 hours",
                approximate_cost=f"{form.currency} {300 + day_num * 50}",
                notes="Estimated - confirm opening hours locally." if slot == "Morning" else None,
            )
            for slot in _TIME_SLOTS
        ]
        days.append(
            ItineraryDay(
                day_number=day_num,
                title=f"Day {day_num} — {interest} & Local Exploration",
                blocks=blocks,
                suggested_restaurants=[f"Popular local restaurant near area {((day_num - 1) % 3) + 1}"],
                transportation_suggestions=["Local taxi/rideshare", "Public transit where available"],
                tips=["Carry water and comfortable footwear.", "Book popular attractions ahead where possible."],
            )
        )
    return days


def _build_hotels(form: TripFormInput) -> list[HotelSuggestion]:
    style_to_price = {
        "Budget": "Low",
        "Moderate": "Mid-range",
        "Luxury": "Premium",
    }
    price_tier = style_to_price.get(form.travel_style, "Mid-range")
    return [
        HotelSuggestion(
            name=f"{form.destination} {form.accommodation_preference} Stay",
            price_range=f"{price_tier} ({form.accommodation_preference} category, estimate only)",
            area="Central / well-connected area",
            why_recommended=f"Matches your {form.travel_style.lower()} travel style and {form.traveler_type.lower()} trip.",
            suitable_for=form.traveler_type,
            is_estimate=True,
        ),
        HotelSuggestion(
            name=f"{form.destination} Alternative Option",
            price_range=f"{price_tier} (slightly lower cost alternative, estimate only)",
            area="Near key attractions",
            why_recommended="A practical, well-reviewed fallback option if the first choice is unavailable.",
            suitable_for=form.traveler_type,
            is_estimate=True,
        ),
    ]


def _build_packing_list(form: TripFormInput) -> list[PackingCategory]:
    categories = [
        PackingCategory(category="Clothing", items=["Comfortable shirts/tops", "Pants/shorts", "Light jacket", "Comfortable walking shoes"]),
        PackingCategory(category="Travel Essentials", items=["Passport/ID", "Tickets/booking confirmations", "Wallet", "Phone + charger", "Power bank"]),
        PackingCategory(category="Health & Personal Care", items=["Personal medicines", "Toiletries", "Sunscreen"]),
    ]
    activity_items = []
    for interest in form.interests:
        lowered = interest.lower()
        if "beach" in lowered:
            activity_items += ["Swimwear", "Beach towel"]
        if "adventure" in lowered or "wildlife" in lowered or "nature" in lowered:
            activity_items += ["Hiking shoes", "Raincoat"]
        if "photography" in lowered:
            activity_items.append("Camera + spare batteries")
    if activity_items:
        categories.append(PackingCategory(category="Activity-Specific", items=sorted(set(activity_items))))
    return categories


def _build_budget(form: TripFormInput) -> BudgetBreakdown:
    line_item_costs = {
        category: round(form.budget * weight, 2) for category, weight in _CATEGORY_WEIGHTS.items()
    }
    analysis = analyze_budget(line_item_costs, form.budget)

    line_items = [BudgetLineItem(category=cat, estimated_cost=cost) for cat, cost in line_item_costs.items()]

    return BudgetBreakdown(
        currency=form.currency,
        line_items=line_items,
        total_estimated_cost=analysis.total_cost,
        user_budget=form.budget,
        budget_status=analysis.status_label,
        percentage_of_budget=analysis.percentage_of_budget,
        optimization_tips=default_optimization_tips(analysis),
    )


def build_demo_plan(form: TripFormInput, optimized: bool = False) -> TravelPlan:
    """Build a complete, schema-valid TravelPlan without calling any external API."""
    budget_multiplier = 0.85 if optimized else 1.0
    adjusted_form = TripFormInput(
        destination=form.destination,
        budget=form.budget,
        currency=form.currency,
        days=form.days,
        interests=form.interests,
        other_interest=form.other_interest,
        travel_style="Budget" if optimized else form.travel_style,
        traveler_type=form.traveler_type,
        accommodation_preference=form.accommodation_preference,
        food_preference=form.food_preference,
        pace=form.pace,
    )

    budget = _build_budget(adjusted_form)
    if optimized:
        # Nudge the demo total down to simulate an optimized/cheaper plan.
        for item in budget.line_items:
            item.estimated_cost = round(item.estimated_cost * budget_multiplier, 2)
        analysis = analyze_budget({li.category: li.estimated_cost for li in budget.line_items}, form.budget)
        budget.total_estimated_cost = analysis.total_cost
        budget.budget_status = analysis.status_label
        budget.percentage_of_budget = analysis.percentage_of_budget
        budget.optimization_tips = default_optimization_tips(analysis)

    return TravelPlan(
        trip_summary=TripSummary(
            destination=form.destination,
            days=form.days,
            travel_style=form.travel_style,
            traveler_type=form.traveler_type,
            summary_text=(
                f"A {form.days}-day {form.travel_style.lower()} trip to {form.destination} "
                f"for a {form.traveler_type.lower()} traveler, focused on "
                f"{', '.join(form.interests) if form.interests else 'general sightseeing'}. "
                "[Demo mode - connect an API key for a fully AI-personalized plan.]"
            ),
        ),
        itinerary=_build_itinerary(adjusted_form),
        hotels=_build_hotels(adjusted_form),
        packing_list=_build_packing_list(adjusted_form),
        budget=budget,
        tips=[
            "Prices shown are estimates only - please verify before booking.",
            "This is demo-mode output; connect a real API key for a fully personalized AI plan.",
            "Check local weather and seasonal conditions closer to your travel date.",
        ],
    )
