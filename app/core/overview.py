"""桌面概览数据。仅返回界面需要的汇总和商品目录。"""

from collections import defaultdict
from datetime import date, timedelta

from app.core import basket, realtime, replenish
from app.db import schema


def overview(today=None):
    today = today or date.today()
    inventory = realtime.inventory_rows()
    records = schema.fetch_sales()
    config = schema.get_config()
    daily = defaultdict(float)
    hourly = defaultdict(float)
    orders = set()
    for row in records:
        stamp = row["ts"]
        day = stamp[:10]
        value = row["qty"] * (row["unit_price"] or 0)
        daily[day] += value
        hourly[day, stamp[11:13] or "00"] += value
        if day == str(today):
            orders.add(row["order_id"])
    dates = [str(today - timedelta(days=i)) for i in reversed(range(60))]
    hours = [[round(hourly[d, f"{h:02}"], 2) for h in range(24)] for d in dates[-2:]]
    series = [round(daily[d], 2) for d in dates]
    suggestions = replenish.build_all_suggestions(
        records,
        inventory,
        lead_time_days=int(float(config["lead_time_days"])),
        service_level=float(config["service_level"]),
        replenish_days=int(float(config["replenish_days"])),
        today=today,
    )
    return dict(
        products=[
            dict(
                id=p["sku_id"],
                name=p["sku_name"] or p["sku_id"],
                category=p["category"] or "—",
                price=p["price"] or 0,
                stock=p["stock_qty"],
            )
            for p in inventory
        ],
        orders=len(orders),
        days=series,
        hours=hours,
        date=str(today),
        supply=[
            dict(
                id=s.sku_id,
                name=s.sku_name or s.sku_id,
                stock=s.stock_qty,
                daily=s.daily_sales,
                left=s.days_left,
                model=s.forecast_model,
                qty=s.suggest_qty,
                urgent=s.urgent,
            )
            for s in suggestions
        ],
    )


def associations():
    products = realtime.inventory_rows()
    profiles = basket.build_basket_profiles(schema.fetch_sales(), {p["sku_id"]: p["cost"] or 0 for p in products})
    names = {p["sku_id"]: p["sku_name"] or p["sku_id"] for p in products}
    rules = basket.mine_rules(
        [set(p.items) for p in profiles],
        profiles=profiles,
        only_positive=True,
        min_support=float(schema.get_config()["min_support"]),
        top_k=50,
    )
    return [
        [
            names.get(r.antecedent, r.antecedent),
            names.get(r.consequent, r.consequent),
            f"{r.support:.1%}",
            f"{r.confidence:.1%}",
            f"{r.lift:.2f}",
            f"¥ {r.profit_incremental:.2f}",
        ]
        for r in rules
    ]
