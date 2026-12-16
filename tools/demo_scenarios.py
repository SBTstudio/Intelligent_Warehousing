"""在项目根目录运行 python -m tools.demo_scenarios，生成独立演示库并回测。"""

import csv
import os
import random
import shutil
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory
from unittest.mock import patch

from app.core import ingest, replenish
from app.db import schema
from app.paths import db_path, resource_path, sample_dir

ROOT = resource_path("data", "sample")
END = date(2026, 12, 15)


def write(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as out:
        csv.writer(out).writerows(rows)


def generate(folder, name, seed):
    rng = random.Random(seed)
    folder.mkdir(exist_ok=True)
    with (ROOT / "products.csv").open(encoding="utf-8-sig") as f:
        header, *goods = csv.reader(f)
    if name != "sparse":
        goods = goods[: 36 if name == "steady" else 60]
    write(folder / "products.csv", [header, *goods])
    rows = [["订单号", "商品编号", "商品名称", "数量", "交易时间", "单价"]]
    sales = Counter()
    orders = 0
    for offset in range(112):
        day = END - timedelta(days=111 - offset)
        traffic = {"steady": 75, "weekend": 150 if day.weekday() >= 5 else 45, "sparse": 32}[name]
        for _ in range(traffic + rng.randint(-5, 5)):
            orders += 1
            ts = f"{day} {rng.randrange(8, 22):02}:{rng.randrange(60):02}"
            pool = goods[:12] if name == "sparse" and rng.random() < 0.85 else goods
            items = set(rng.sample(range(len(pool)), rng.randint(1, 4)))
            if rng.random() < 0.25:
                pair = rng.choice([0, 2, 4, 6, 8])
                items.update([pair, pair + 1])
            for i in sorted(items):
                sku, title, _, _, price = goods[i]
                qty = rng.choice([1, 1, 1, 2, 3])
                sales[sku] += qty
                rows.append([f"{name.upper()}{orders:06}", sku, title, qty, ts, price])
    write(folder / "receipts.csv", rows)
    stocks = [["商品编号", "商品名称", "库存数量", "进货成本", "快照时间"]]
    for i, (sku, title, _, cost, _) in enumerate(goods):
        cover = [0, 2, 5, 9, 15, 35][i % 6]
        stocks.append([sku, title, round(sales[sku] * cover / 112), cost, f"{END} 22:00"])
    write(folder / "inventory.csv", stocks)
    return orders


def simulate(records):
    series = defaultdict(Counter)
    for row in records:
        series[row["sku_id"]][row["ts"][:10]] += row["qty"]
    errors = [[], []]
    for counts in series.values():
        values = [counts[str(END - timedelta(days=i))] for i in reversed(range(112))]
        for cut in range(91, 112, 3):
            history = values[:cut]
            actual = sum(values[cut : cut + 3])
            errors[0].append(abs(3 * replenish.exponential_smoothing(history) - actual))
            errors[1].append(abs(replenish.forecast(history, 3, 10).lead_demand - actual))
    return [round(mean(e), 4) for e in errors]


def run(name, seed):
    with patch.dict(os.environ, QIANSI_DEMO=name), TemporaryDirectory() as tmp:
        folder = Path(tmp) / name
        orders = generate(folder, name, seed)
        book = Path(tmp) / "app.db"
        with patch.object(schema, "DB_PATH", book):
            schema.init_db()
            for file, validate, insert in [
                ("products", ingest.validate_products, schema.insert_products),
                ("receipts", ingest.validate_receipt, schema.insert_sales),
                ("inventory", ingest.validate_inventory, schema.insert_inventory),
            ]:
                result = validate(folder / f"{file}.csv")
                if not result.ok or result.warnings:
                    raise ValueError((result.errors[:2], result.warnings[:2]))
                insert(result.rows)
            schema.analyze()
            records = schema.fetch_sales()
            inventory = schema.fetch_inventory()
            assert len({r["order_id"] for r in records}) == orders
            suggestions = replenish.build_all_suggestions(records, inventory, today=END + timedelta(days=1))
            assert len(suggestions) == len(inventory) == len(schema.fetch_products())
            assert all(s.suggest_qty >= 0 and s.safety_stock >= 0 for s in suggestions)
            print(
                name,
                seed,
                len(inventory),
                orders,
                len(records),
                sum(s.urgent for s in suggestions),
                simulate(records),
                flush=True,
            )
            if seed == 42 and not db_path().exists() and not sample_dir().exists():
                shutil.copytree(folder, sample_dir())
                db_path().parent.mkdir(parents=True, exist_ok=True)
                schema.backup_to(db_path())


if __name__ == "__main__":
    for scenario in ("steady", "weekend", "sparse"):
        for seed in (42, 43, 44):
            run(scenario, seed)
