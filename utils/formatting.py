"""
utils/formatting.py
--------------------
Presentation-layer helpers: currency formatting and exporting a
TravelPlan to a Markdown document the user can download.
"""

from __future__ import annotations

from src.models import TravelPlan

_CURRENCY_SYMBOLS = {
    "INR": "₹",
    "USD": "$",
    "EUR": "€",
    "GBP": "£",
    "JPY": "¥",
}


def format_currency(amount: float, currency: str) -> str:
    symbol = _CURRENCY_SYMBOLS.get(currency.upper(), currency.upper() + " ")
    return f"{symbol}{amount:,.2f}"


def plan_to_markdown(plan: TravelPlan) -> str:
    """Render a TravelPlan as a shareable/downloadable Markdown document."""
    lines: list[str] = []
    ts = plan.trip_summary

    lines.append(f"# Wanderly Travel Plan — {ts.destination}")
    lines.append("")
    lines.append(f"**Duration:** {ts.days} days  ")
    lines.append(f"**Style:** {ts.travel_style} | **Traveler type:** {ts.traveler_type}")
    lines.append("")
    lines.append(ts.summary_text)
    lines.append("")

    lines.append("## 🗺️ Itinerary")
    for day in plan.itinerary:
        lines.append(f"### {day.title}")
        for block in day.blocks:
            note = f" — _{block.notes}_" if block.notes else ""
            lines.append(
                f"- **{block.time_of_day}:** {block.activity} @ {block.location} "
                f"({block.duration}, approx. {block.approximate_cost}){note}"
            )
        if day.suggested_restaurants:
            lines.append(f"- 🍽️ Restaurants: {', '.join(day.suggested_restaurants)}")
        if day.transportation_suggestions:
            lines.append(f"- 🚕 Transport: {', '.join(day.transportation_suggestions)}")
        if day.tips:
            lines.append(f"- 💡 Tips: {'; '.join(day.tips)}")
        lines.append("")

    lines.append("## 🏨 Hotels")
    for hotel in plan.hotels:
        lines.append(f"- **{hotel.name}** ({hotel.price_range}) — {hotel.area}. {hotel.why_recommended}")
    lines.append("")

    lines.append("## 🎒 Packing List")
    for category in plan.packing_list:
        lines.append(f"**{category.category}:** {', '.join(category.items)}")
    lines.append("")

    lines.append("## 💰 Budget")
    for item in plan.budget.line_items:
        lines.append(f"- {item.category}: {format_currency(item.estimated_cost, plan.budget.currency)}")
    lines.append(
        f"\n**Total estimated cost:** {format_currency(plan.budget.total_estimated_cost, plan.budget.currency)}  "
    )
    lines.append(f"**Your budget:** {format_currency(plan.budget.user_budget, plan.budget.currency)}  ")
    if plan.budget.budget_status:
        lines.append(f"**Status:** {plan.budget.budget_status}")
    if plan.budget.optimization_tips:
        lines.append("\n**Ways to reduce cost:**")
        for tip in plan.budget.optimization_tips:
            lines.append(f"- {tip}")
    lines.append("")

    lines.append("## 💡 Travel Tips")
    for tip in plan.tips:
        lines.append(f"- {tip}")
    lines.append("")

    lines.append("---")
    lines.append(
        "_Prices and availability are AI-generated estimates only. Please verify important "
        "details before booking. Wanderly is a planning assistant, not a booking service._"
    )

    return "\n".join(lines)
