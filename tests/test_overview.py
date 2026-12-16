from datetime import date

import pytest

from app.core import overview, realtime
from app.db import schema


@pytest.fixture()
def ledger(tmp_path, monkeypatch):
    monkeypatch.setattr(schema, "DB_PATH", tmp_path / "overview.db")
    schema.init_db()


def test_empty_ledger(ledger):
    data = overview.overview(date(2026, 12, 16))
    assert data["orders"] == 0
    assert data["days"] == [0] * 60
    assert not data["products"] and not data["supply"]
    assert overview.associations() == []


def test_overview_tickets_and_periods(ledger):
    schema.set_config("api_key", "excluded-setting")
    for sku in ["A", "B"]:
        realtime.save_product(sku, sku, "食品", cost=1, price=3, stock_qty=10, ts="2026-12-14 10:00:00")
    realtime.checkout_cart([{"sku_id": "A", "qty": 2}], ts="2026-12-15 23:45:00")
    realtime.checkout_cart([{"sku_id": "A", "qty": 1}, {"sku_id": "B", "qty": 2}], ts="2026-12-16 00:00:00")
    data = overview.overview(date(2026, 12, 16))
    assert data["orders"] == 1
    assert data["hours"][0][-1] == 6
    assert data["hours"][1][0] == 9
    assert data["days"][-2:] == [6, 9]
    assert [p["stock"] for p in data["products"]] == [7, 8]
    assert "excluded-setting" not in str(data)
