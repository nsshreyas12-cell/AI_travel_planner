"""
tests/test_app.py
-------------------
Test 4 (error handling), Test 5 (Streamlit app startup), and
Test 6 (edge cases) from spec section 28.

Test 5 uses Streamlit's AppTest harness (streamlit.testing.v1) to verify
the app boots and renders its main components without exceptions, running
against demo mode so no live API/network call is required.
"""

from unittest.mock import patch

import pytest

from config import Settings
from src import ai_engine
from src.travel_planner import TravelPlannerError, generate_plan
from src.validators import TripFormInput

# ---------------------------------------------------------------------
# Test 4 — Error handling
# ---------------------------------------------------------------------


def make_settings(**overrides) -> Settings:
    base = dict(
        anthropic_api_key="fake-key",
        model_name="claude-sonnet-4-6",
        request_timeout_seconds=10,
        max_retries=1,
        demo_mode=False,
    )
    base.update(overrides)
    return Settings(**base)


def sample_form(**overrides) -> TripFormInput:
    base = dict(destination="Goa", budget=15000, currency="INR", days=2, interests=["Beaches"])
    base.update(overrides)
    return TripFormInput(**base)


class TestErrorHandling:
    def test_missing_api_key_raises_specific_error(self):
        cfg = make_settings(anthropic_api_key=None, demo_mode=False)
        with pytest.raises(ai_engine.MissingAPIKeyError):
            ai_engine.generate_travel_plan(sample_form(), cfg=cfg)

    @patch("src.ai_engine._call_anthropic")
    def test_invalid_ai_response_raises_parsing_error(self, mock_call):
        mock_call.return_value = "not json"
        cfg = make_settings(max_retries=0)
        with pytest.raises(ai_engine.AIResponseParsingError):
            ai_engine.generate_travel_plan(sample_form(), cfg=cfg)

    def test_planner_raises_travel_planner_error_on_invalid_form(self):
        bad_form = sample_form(destination="", budget=-1, days=0, interests=[])
        with pytest.raises(TravelPlannerError) as exc_info:
            generate_plan(bad_form)
        assert len(exc_info.value.validation_result.errors) > 0

    def test_planner_error_does_not_call_ai_engine(self):
        bad_form = sample_form(destination="")
        with patch("src.travel_planner.ai_engine.generate_travel_plan") as mock_gen:
            with pytest.raises(TravelPlannerError):
                generate_plan(bad_form)
            mock_gen.assert_not_called()


# ---------------------------------------------------------------------
# Test 5 — Streamlit application smoke test
# ---------------------------------------------------------------------


class TestStreamlitAppStartup:
    def test_app_starts_without_exception(self):
        """
        Uses Streamlit's built-in AppTest harness to run app.py headlessly.
        Forces demo mode via env var so this never attempts a live API call.
        """
        streamlit_testing = pytest.importorskip("streamlit.testing.v1")
        import os

        os.environ["TRIPGENIE_DEMO_MODE"] = "true"

        at = streamlit_testing.AppTest.from_file("../app.py")
        at.run(timeout=30)

        assert not at.exception, f"App raised an exception on startup: {at.exception}"

    def test_key_widgets_are_present(self):
        streamlit_testing = pytest.importorskip("streamlit.testing.v1")
        import os

        os.environ["TRIPGENIE_DEMO_MODE"] = "true"

        at = streamlit_testing.AppTest.from_file("../app.py")
        at.run(timeout=30)

        assert len(at.text_input) > 0  # destination input present
        assert len(at.button) > 0  # generate/reset buttons present


# ---------------------------------------------------------------------
# Test 6 — Edge cases
# ---------------------------------------------------------------------


class TestEdgeCases:
    def test_very_low_budget_demo_mode(self):
        cfg = make_settings(demo_mode=True, anthropic_api_key=None)
        plan = ai_engine.generate_travel_plan(sample_form(budget=1), cfg=cfg)
        assert plan.budget.user_budget == 1

    def test_very_high_budget_demo_mode(self):
        cfg = make_settings(demo_mode=True, anthropic_api_key=None)
        plan = ai_engine.generate_travel_plan(sample_form(budget=10_000_000), cfg=cfg)
        assert plan.budget.user_budget == 10_000_000

    def test_one_day_trip(self):
        cfg = make_settings(demo_mode=True, anthropic_api_key=None)
        plan = ai_engine.generate_travel_plan(sample_form(days=1), cfg=cfg)
        assert len(plan.itinerary) == 1
        assert plan.itinerary[0].day_number == 1

    def test_maximum_supported_trip_duration(self):
        cfg = make_settings(demo_mode=True, anthropic_api_key=None)
        plan = ai_engine.generate_travel_plan(sample_form(days=30), cfg=cfg)
        assert len(plan.itinerary) == 30
        assert plan.itinerary[-1].day_number == 30

    def test_empty_optional_preferences_use_defaults(self):
        form = TripFormInput(
            destination="Manali",
            budget=20000,
            currency="INR",
            days=3,
            interests=["Adventure"],
            # travel_style, traveler_type, accommodation_preference, food_preference,
            # pace all left as dataclass defaults
        )
        cfg = make_settings(demo_mode=True, anthropic_api_key=None)
        plan = ai_engine.generate_travel_plan(form, cfg=cfg)
        assert plan.trip_summary.travel_style == "Moderate"
        assert plan.trip_summary.traveler_type == "Solo"

    def test_days_just_below_minimum_is_invalid(self):
        from src.validators import validate_days

        assert not validate_days(0).is_valid

    def test_days_just_above_maximum_is_invalid(self):
        from src.validators import validate_days

        assert not validate_days(31).is_valid
