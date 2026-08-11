"""
tests/test_ai_output.py
-------------------------
Test 3 (spec section 28): AI response validation.

Uses mocked AI responses (via unittest.mock) so these tests never make
a live network/API call. Verifies:
- JSON extraction handles clean JSON, fenced JSON, and JSON with prose around it
- Valid schema-conforming responses parse into a TravelPlan
- Malformed/invalid responses raise AIResponseParsingError
- generate_travel_plan() retries once on a bad response before giving up
- Demo mode produces a schema-valid TravelPlan without any API call
"""

import json
from unittest.mock import MagicMock, patch

import pytest
from pydantic import ValidationError

from config import Settings
from src import ai_engine
from src.models import TravelPlan
from src.validators import TripFormInput

VALID_PLAN_DICT = {
    "trip_summary": {
        "destination": "Goa",
        "days": 2,
        "travel_style": "Moderate",
        "traveler_type": "Solo",
        "summary_text": "A relaxing 2-day beach trip to Goa.",
    },
    "itinerary": [
        {
            "day_number": 1,
            "title": "Day 1 — Arrival",
            "blocks": [
                {
                    "time_of_day": "Morning",
                    "activity": "Check in and relax on the beach",
                    "location": "Baga Beach",
                    "duration": "3 hours",
                    "approximate_cost": "INR 0",
                    "notes": None,
                }
            ],
            "suggested_restaurants": ["Beach Shack Cafe"],
            "transportation_suggestions": ["Local taxi"],
            "tips": ["Carry sunscreen."],
        },
        {
            "day_number": 2,
            "title": "Day 2 — Exploration",
            "blocks": [
                {
                    "time_of_day": "Afternoon",
                    "activity": "Visit Fort Aguada",
                    "location": "Fort Aguada",
                    "duration": "2 hours",
                    "approximate_cost": "INR 200",
                    "notes": "Estimate only",
                }
            ],
            "suggested_restaurants": [],
            "transportation_suggestions": [],
            "tips": [],
        },
    ],
    "hotels": [
        {
            "name": "Sea View Resort",
            "price_range": "INR 3000-4000/night",
            "area": "Baga",
            "why_recommended": "Central and beach-adjacent.",
            "suitable_for": "Solo",
            "is_estimate": True,
        }
    ],
    "packing_list": [{"category": "Clothing", "items": ["Swimwear", "Sunglasses"]}],
    "budget": {
        "currency": "INR",
        "line_items": [
            {"category": "Accommodation", "estimated_cost": 7000},
            {"category": "Food", "estimated_cost": 3000},
        ],
        "total_estimated_cost": 10000,
        "user_budget": 15000,
        "optimization_tips": [],
    },
    "tips": ["Book beach shacks ahead in peak season."],
}


def make_settings(**overrides) -> Settings:
    base = dict(
        anthropic_api_key="fake-key-for-test",
        model_name="claude-sonnet-4-6",
        request_timeout_seconds=10,
        max_retries=1,
        demo_mode=False,
    )
    base.update(overrides)
    return Settings(**base)


def sample_form(**overrides) -> TripFormInput:
    base = dict(
        destination="Goa",
        budget=15000,
        currency="INR",
        days=2,
        interests=["Beaches"],
    )
    base.update(overrides)
    return TripFormInput(**base)


class TestExtractJson:
    def test_clean_json(self):
        raw = json.dumps({"a": 1})
        assert ai_engine._extract_json(raw) == {"a": 1}

    def test_fenced_json(self):
        raw = f"```json\n{json.dumps({'a': 1})}\n```"
        assert ai_engine._extract_json(raw) == {"a": 1}

    def test_json_with_surrounding_prose(self):
        raw = f"Here is your plan:\n{json.dumps({'a': 1})}\nHope that helps!"
        assert ai_engine._extract_json(raw) == {"a": 1}

    def test_invalid_json_raises(self):
        with pytest.raises(ai_engine.AIResponseParsingError):
            ai_engine._extract_json("this is not json at all")


class TestParseAndValidate:
    def test_valid_plan_parses(self):
        plan = ai_engine._parse_and_validate(json.dumps(VALID_PLAN_DICT))
        assert isinstance(plan, TravelPlan)
        assert plan.trip_summary.destination == "Goa"
        assert len(plan.itinerary) == 2

    def test_missing_required_field_raises(self):
        broken = json.loads(json.dumps(VALID_PLAN_DICT))
        del broken["budget"]
        with pytest.raises(ai_engine.AIResponseParsingError):
            ai_engine._parse_and_validate(json.dumps(broken))

    def test_empty_itinerary_raises(self):
        broken = json.loads(json.dumps(VALID_PLAN_DICT))
        broken["itinerary"] = []
        with pytest.raises(ai_engine.AIResponseParsingError):
            ai_engine._parse_and_validate(json.dumps(broken))

    def test_negative_cost_raises(self):
        broken = json.loads(json.dumps(VALID_PLAN_DICT))
        broken["budget"]["line_items"][0]["estimated_cost"] = -500
        with pytest.raises(ai_engine.AIResponseParsingError):
            ai_engine._parse_and_validate(json.dumps(broken))


class TestGenerateTravelPlanWithMockedAPI:
    @patch("src.ai_engine._call_anthropic")
    def test_successful_generation(self, mock_call):
        mock_call.return_value = json.dumps(VALID_PLAN_DICT)
        plan = ai_engine.generate_travel_plan(sample_form(), cfg=make_settings())
        assert isinstance(plan, TravelPlan)
        mock_call.assert_called_once()

    @patch("src.ai_engine._call_anthropic")
    def test_retries_once_on_bad_json_then_succeeds(self, mock_call):
        mock_call.side_effect = ["not valid json {{{", json.dumps(VALID_PLAN_DICT)]
        plan = ai_engine.generate_travel_plan(sample_form(), cfg=make_settings(max_retries=1))
        assert isinstance(plan, TravelPlan)
        assert mock_call.call_count == 2

    @patch("src.ai_engine._call_anthropic")
    def test_gives_up_after_exhausting_retries(self, mock_call):
        mock_call.return_value = "still not valid json"
        with pytest.raises(ai_engine.AIResponseParsingError):
            ai_engine.generate_travel_plan(sample_form(), cfg=make_settings(max_retries=1))
        assert mock_call.call_count == 2  # 1 initial + 1 retry

    def test_missing_api_key_raises_before_any_call(self):
        cfg = make_settings(anthropic_api_key=None, demo_mode=False)
        with pytest.raises(ai_engine.MissingAPIKeyError):
            ai_engine.generate_travel_plan(sample_form(), cfg=cfg)


class TestDemoModeGeneratesValidPlan:
    def test_demo_mode_returns_schema_valid_plan(self):
        cfg = make_settings(demo_mode=True, anthropic_api_key=None)
        plan = ai_engine.generate_travel_plan(sample_form(days=3), cfg=cfg)
        assert isinstance(plan, TravelPlan)
        assert len(plan.itinerary) == 3
        assert plan.budget.user_budget == 15000

    def test_demo_mode_never_calls_the_api(self):
        cfg = make_settings(demo_mode=True, anthropic_api_key=None)
        with patch("src.ai_engine._call_anthropic") as mock_call:
            ai_engine.generate_travel_plan(sample_form(), cfg=cfg)
            mock_call.assert_not_called()
