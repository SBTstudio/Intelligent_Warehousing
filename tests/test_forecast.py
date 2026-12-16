from datetime import date

import pytest

from app.core.forecast import exponential_smoothing, forecast
from app.core.replenish import build_all_suggestions, build_suggestion


def test_short_history_falls_back():
    values = [1, 2, 5]
    result = forecast(values, 3, 10)
    assert result.model == "ses"
    assert result.lead_rmse is None
    assert result.daily == pytest.approx(exponential_smoothing(values))


def test_weekly_forecast_uses_distinct_horizons():
    result = build_suggestion("a", "", 5, [1, 2, 3, 4, 5, 6, 7] * 9, 3)
    assert result.forecast_model == "holt_winters"
    assert result.lead_rmse == 0
    assert result.reorder_point == pytest.approx(6 + result.safety_stock, abs=0.001)
    assert result.suggest_qty == 34 + 5 - 5
    assert result.urgent


def test_sparse_demand_and_zero_lead():
    values = ([5] + [0] * 9) * 9
    assert forecast(values, 3, 10).model == "croston_sba"
    assert build_suggestion("a", "", 5, values, 0).safety_stock == 0


def test_batch_ends_at_last_receipt():
    rows = [{"sku_id": sku, "qty": 1, "date": date(2026, 1, day)} for sku, day in [("a", 1), ("b", 10)]]
    items = build_all_suggestions(rows, [], today=date(2026, 2, 1))
    assert {s.sku_id: s.sample_days for s in items} == {"a": 10, "b": 1}
