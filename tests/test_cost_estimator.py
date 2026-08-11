"""
tests/test_cost_estimator.py
------------------------------
Test 2 (spec section 28): cost calculation.
Verifies category totals, overall total, and budget comparison/status logic.
"""

import pytest

from src.cost_estimator import (
    STATUS_SIGNIFICANTLY_OVER,
    STATUS_SLIGHTLY_OVER,
    STATUS_WITHIN,
    analyze_budget,
    calculate_total,
    default_optimization_tips,
    determine_status,
    needs_optimization,
)


class TestCalculateTotal:
    def test_sums_all_categories(self):
        total = calculate_total({"Food": 1000, "Transport": 2000, "Hotel": 3000})
        assert total == 6000

    def test_empty_dict_returns_zero(self):
        assert calculate_total({}) == 0

    def test_ignores_negative_values_defensively(self):
        total = calculate_total({"Food": 1000, "Bad": -500})
        assert total == 1000

    def test_rounds_to_two_decimals(self):
        total = calculate_total({"A": 100.111, "B": 200.222})
        assert total == 300.33


class TestDetermineStatus:
    def test_within_budget(self):
        key, label = determine_status(total_cost=8000, user_budget=10000)
        assert key == STATUS_WITHIN
        assert "🟢" in label

    def test_exactly_at_budget_is_within(self):
        key, _ = determine_status(total_cost=10000, user_budget=10000)
        assert key == STATUS_WITHIN

    def test_slightly_over_budget(self):
        key, label = determine_status(total_cost=11000, user_budget=10000)  # 110%
        assert key == STATUS_SLIGHTLY_OVER
        assert "🟡" in label

    def test_significantly_over_budget(self):
        key, label = determine_status(total_cost=16000, user_budget=10000)  # 160%
        assert key == STATUS_SIGNIFICANTLY_OVER
        assert "🔴" in label

    def test_zero_budget_defensive_fallback(self):
        key, _ = determine_status(total_cost=100, user_budget=0)
        assert key == STATUS_SIGNIFICANTLY_OVER


class TestAnalyzeBudget:
    def test_within_budget_analysis(self):
        analysis = analyze_budget({"Food": 3000, "Hotel": 5000}, user_budget=10000)
        assert analysis.total_cost == 8000
        assert analysis.status_key == STATUS_WITHIN
        assert analysis.percentage_of_budget == 80.0
        assert analysis.difference == -2000

    def test_over_budget_analysis(self):
        analysis = analyze_budget({"Food": 6000, "Hotel": 8000}, user_budget=10000)
        assert analysis.total_cost == 14000
        assert analysis.status_key == STATUS_SIGNIFICANTLY_OVER
        assert analysis.percentage_of_budget == 140.0
        assert analysis.difference == 4000

    @pytest.mark.parametrize(
        "line_items,budget,expected_needs_opt",
        [
            ({"Food": 1000}, 10000, False),
            ({"Food": 11000}, 10000, True),
            ({"Food": 20000}, 10000, True),
        ],
    )
    def test_needs_optimization(self, line_items, budget, expected_needs_opt):
        analysis = analyze_budget(line_items, budget)
        assert needs_optimization(analysis) is expected_needs_opt


class TestDefaultOptimizationTips:
    def test_no_tips_when_within_budget(self):
        analysis = analyze_budget({"Food": 1000}, 10000)
        assert default_optimization_tips(analysis) == []

    def test_tips_present_when_over_budget(self):
        analysis = analyze_budget({"Food": 12000}, 10000)
        tips = default_optimization_tips(analysis)
        assert len(tips) > 0

    def test_extra_tip_for_significantly_over(self):
        slightly = analyze_budget({"Food": 10500}, 10000)  # 105%
        significantly = analyze_budget({"Food": 16000}, 10000)  # 160%
        assert len(default_optimization_tips(significantly)) > len(default_optimization_tips(slightly))
