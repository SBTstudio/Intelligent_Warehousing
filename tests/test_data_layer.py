"""数据层测试 —— 这些测试现在应该全部通过。

运行：
    .venv/Scripts/python.exe -m pytest tests/ -v
"""

import csv
from pathlib import Path

from app.core import ingest
from app.db import schema

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "data" / "sample"


def test_sample_files_exist():
    for name in ("receipts.csv", "products.csv", "inventory.csv", "receipts_dirty.csv"):
        assert (SAMPLE / name).exists(), f"缺少示例数据 {name}，请先运行 tools/make_fake_data.py"


def test_receipts_has_expected_columns():
    with (SAMPLE / "receipts.csv").open(encoding="utf-8-sig") as f:
        header = next(csv.reader(f))
    mapped = set(ingest.normalize_columns(header).values())
    assert {"order_id", "sku_id", "qty", "date", "unit_price"} <= mapped


def test_receipts_volume_is_reasonable():
    result = ingest.validate_receipt(SAMPLE / "receipts.csv")
    assert result.ok
    # 商超模拟数据：约 180 天、2.7 万张小票、8 万条明细
    assert 50_000 < len(result.rows) < 150_000


def test_all_skus_in_receipts_have_profile():
    products = ingest.validate_products(SAMPLE / "products.csv")
    receipts = ingest.validate_receipt(SAMPLE / "receipts.csv")
    known = {r["sku_id"] for r in products.rows}
    used = {r["sku_id"] for r in receipts.rows}
    assert used <= known, f"小票里出现了没有档案的 SKU：{used - known}"


def test_dirty_file_contains_invalid_rows():
    """故意造错的文件必须真的有问题，否则测不出校验逻辑。"""
    with (SAMPLE / "receipts_dirty.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    bad = 0
    for r in rows:
        if not r["sku_id"]:
            bad += 1
        elif int(float(r["qty"])) < 0:
            bad += 1
        elif "昨天" in r["date"]:
            bad += 1
        elif "." in r["qty"]:
            bad += 1
    assert bad >= 4, f"脏数据文件里只找到 {bad} 处问题，应该有 4 处以上"


def test_database_roundtrip():
    """建表 → 写入 → 读出，走一遍完整链路。"""
    schema.init_db()
    _cleanup_test_rows()

    n = schema.insert_products(
        [{"sku_id": "TEST01", "sku_name": "测试商品", "category": "测试", "cost": 1.0, "price": 2.0}]
    )
    assert n == 1

    n = schema.insert_sales(
        [{"order_id": "TEST_ORDER", "ts": "2026-01-01 10:00", "sku_id": "TEST01",
          "qty": 3, "unit_price": 2.0}]
    )
    assert n == 1

    schema.insert_inventory([{"sku_id": "TEST01", "stock_qty": 20}])

    rows = schema.fetch_sales(since="2026-01-01")
    mine = [r for r in rows if r["sku_id"] == "TEST01"]
    assert len(mine) == 1
    assert mine[0]["qty"] == 3

    inv = {r["sku_id"]: r for r in schema.fetch_inventory()}
    assert inv["TEST01"]["stock_qty"] == 20

    _cleanup_test_rows()


def test_reimport_is_idempotent():
    """同一个订单重复导入，明细不应该翻倍（三年数据下这是致命问题）。"""
    schema.init_db()
    row = [{"order_id": "DUP_ORDER", "ts": "2026-02-01 10:00", "sku_id": "TEST01",
            "qty": 2, "unit_price": 2.0}]

    _cleanup_test_rows()
    schema.insert_products(
        [{"sku_id": "TEST01", "sku_name": "测试商品", "category": "测试", "cost": 1.0, "price": 2.0}]
    )
    for _ in range(3):
        schema.insert_sales(row)

    mine = [r for r in schema.fetch_sales(since="2026-02-01") if r["order_id"] == "DUP_ORDER"]
    assert len(mine) == 1, f"重复导入产生了 {len(mine)} 条明细"
    _cleanup_test_rows()


def _cleanup_test_rows():
    """清掉本测试文件写进去的临时数据，保证测试可重复运行。"""
    with schema.get_conn() as conn:
        conn.execute("DELETE FROM transaction_items WHERE sku_id='TEST01'")
        conn.execute("DELETE FROM transactions WHERE order_id IN ('TEST_ORDER','DUP_ORDER')")
        conn.execute("DELETE FROM products WHERE sku_id='TEST01'")
        conn.execute("DELETE FROM inventory WHERE sku_id='TEST01'")


def test_config_defaults_and_write():
    schema.init_db()
    cfg = schema.get_config()
    assert "service_level" in cfg and "min_support" in cfg
    assert cfg["llm_provider"] == "ollama"
    assert "api_base_url" in cfg and "api_model" in cfg

    schema.set_config("min_support", "0.025")
    assert schema.get_config()["min_support"] == "0.025"
    schema.set_config("min_support", "0.010")  # 改回去，不影响其他测试


def test_clear_business_data_keeps_config_and_sample_files(tmp_path, monkeypatch):
    monkeypatch.setattr(schema, "DB_PATH", tmp_path / "clear.db")
    schema.init_db()
    schema.insert_products(
        [{"sku_id": "CLEAR01", "sku_name": "待清空", "category": "测试", "cost": 1, "price": 2}]
    )
    schema.insert_sales(
        [{"order_id": "CLEAR_ORDER", "ts": "2026-01-01 10:00", "sku_id": "CLEAR01", "qty": 1, "unit_price": 2}]
    )
    schema.set_config("min_support", "0.025")
    before = {p.name: p.stat().st_size for p in SAMPLE.glob("*.csv")}

    counts = schema.clear_business_data()

    assert counts["products"] == 1
    assert counts["transaction_items"] == 1
    stats = schema.db_stats()
    assert stats["products"] == 0
    assert stats["transaction_items"] == 0
    assert schema.get_config()["min_support"] == "0.025"
    after = {p.name: p.stat().st_size for p in SAMPLE.glob("*.csv")}
    assert before == after, "一键清空不能删除 data/sample 下的演示 CSV"
