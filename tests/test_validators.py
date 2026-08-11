"""
tests/test_validators.py
-------------------------
Test 1 (spec section 28): input validation.
Covers empty destination, invalid budget, invalid number of days,
missing interests, and valid-input happy paths.
"""

import pytest

from src.validators import (
    TripFormInput,
    validate_budget,
    validate_days,
    validate_destination,
    validate_interests,
    validate_trip_form,
)


class TestValidateDestination:
    def test_empty_string_is_invalid(self):
        result = validate_destination("")
        assert not result.is_valid
        assert result.errors

    def test_whitespace_only_is_invalid(self):
        result = validate_destination("   ")
        assert not result.is_valid

    def test_none_is_invalid(self):
        result = validate_destination(None)
        assert not result.is_valid

    def test_too_short_is_invalid(self):
        result = validate_destination("A")
        assert not result.is_valid

    def test_valid_destination(self):
        result = validate_destination("Goa")
        assert result.is_valid
        assert result.errors == []


class TestValidateBudget:
    def test_negative_budget_is_invalid(self):
        result = validate_budget(-100)
        assert not result.is_valid

    def test_zero_budget_is_invalid(self):
        result = validate_budget(0)
        assert not result.is_valid

    def test_none_budget_is_invalid(self):
        result = validate_budget(None)
        assert not result.is_valid

    def test_non_numeric_budget_is_invalid(self):
        result = validate_budget("not-a-number")
        assert not result.is_valid

    def test_valid_budget(self):
        result = validate_budget(50000)
        assert result.is_valid


class TestValidateDays:
    def test_zero_days_is_invalid(self):
        result = validate_days(0)
        assert not result.is_valid

    def test_negative_days_is_invalid(self):
        result = validate_days(-3)
        assert not result.is_valid

    def test_too_many_days_is_invalid(self):
        result = validate_days(99)
        assert not result.is_valid

    def test_none_days_is_invalid(self):
        result = validate_days(None)
        assert not result.is_valid

    @pytest.mark.parametrize("days", [1, 5, 15, 30])
    def test_valid_days_range(self, days):
        result = validate_days(days)
        assert result.is_valid


class TestValidateInterests:
    def test_empty_interests_no_custom_is_invalid(self):
        result = validate_interests([], "")
        assert not result.is_valid

    def test_none_interests_no_custom_is_invalid(self):
        result = validate_interests(None, None)
        assert not result.is_valid

    def test_empty_interests_with_custom_is_valid(self):
        result = validate_interests([], "scuba diving")
        assert result.is_valid

    def test_selected_interests_is_valid(self):
        result = validate_interests(["Beaches", "Food"])
        assert result.is_valid


class TestValidateTripForm:
    def _valid_form(self, **overrides) -> TripFormInput:
        base = dict(
            destination="Goa",
            budget=50000,
            currency="INR",
            days=5,
            interests=["Beaches", "Food"],
        )
        base.update(overrides)
        return TripFormInput(**base)

    def test_fully_valid_form(self):
        result = validate_trip_form(self._valid_form())
        assert result.is_valid
        assert result.errors == []

    def test_missing_destination_reports_error(self):
        result = validate_trip_form(self._valid_form(destination=""))
        assert not result.is_valid
        assert any("destination" in e.lower() for e in result.errors)

    def test_invalid_budget_reports_error(self):
        result = validate_trip_form(self._valid_form(budget=-1))
        assert not result.is_valid
        assert any("budget" in e.lower() for e in result.errors)

    def test_invalid_days_reports_error(self):
        result = validate_trip_form(self._valid_form(days=0))
        assert not result.is_valid
        assert any("days" in e.lower() for e in result.errors)

    def test_missing_interests_reports_error(self):
        result = validate_trip_form(self._valid_form(interests=[]))
        assert not result.is_valid
        assert any("interest" in e.lower() for e in result.errors)

    def test_multiple_errors_all_collected(self):
        form = self._valid_form(destination="", budget=0, days=0, interests=[])
        result = validate_trip_form(form)
        assert not result.is_valid
        assert len(result.errors) == 4
