"""
src/models.py
-------------
Pydantic schemas defining the structured contract the AI must return.
Using strict schemas means the app never has to parse loose/free-form
text from the LLM - any response that doesn't match this shape is
treated as an error and triggers a retry / friendly failure message.
"""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class ActivityBlock(BaseModel):
    time_of_day: str = Field(..., description="Morning, Afternoon, or Evening")
    activity: str
    location: str
    duration: str = Field(..., description="Approximate duration, e.g. '2 hours'")
    approximate_cost: str = Field(..., description="Approximate cost as a display string")
    notes: Optional[str] = None


class ItineraryDay(BaseModel):
    day_number: int
    title: str
    blocks: List[ActivityBlock]
    suggested_restaurants: List[str] = Field(default_factory=list)
    transportation_suggestions: List[str] = Field(default_factory=list)
    tips: List[str] = Field(default_factory=list)


class HotelSuggestion(BaseModel):
    name: str
    price_range: str
    area: str
    why_recommended: str
    suitable_for: str
    is_estimate: bool = True


class PackingCategory(BaseModel):
    category: str
    items: List[str]


class BudgetLineItem(BaseModel):
    category: str
    estimated_cost: float = Field(..., ge=0)


class BudgetBreakdown(BaseModel):
    currency: str
    line_items: List[BudgetLineItem]
    total_estimated_cost: float = Field(..., ge=0)
    user_budget: float = Field(..., ge=0)
    # status/percentage are computed in code (cost_estimator.py), not trusted
    # blindly from the LLM - these are optional here and filled in after.
    budget_status: Optional[str] = None
    percentage_of_budget: Optional[float] = None
    optimization_tips: List[str] = Field(default_factory=list)


class TripSummary(BaseModel):
    destination: str
    days: int
    travel_style: str
    traveler_type: str
    summary_text: str


class TravelPlan(BaseModel):
    trip_summary: TripSummary
    itinerary: List[ItineraryDay]
    hotels: List[HotelSuggestion]
    packing_list: List[PackingCategory]
    budget: BudgetBreakdown
    tips: List[str]

    @field_validator("itinerary")
    @classmethod
    def itinerary_must_not_be_empty(cls, v: List[ItineraryDay]) -> List[ItineraryDay]:
        if not v:
            raise ValueError("itinerary must contain at least one day")
        return v
