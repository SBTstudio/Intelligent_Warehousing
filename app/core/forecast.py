"""按提前期累计需求的滚动预测误差选择模型。"""

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Forecast:
    model: str
    daily: float
    lead_demand: float
    cycle_demand: float
    lead_rmse: float | None


def exponential_smoothing(values: list[float], alpha: float = 0.3) -> float:
    """单指数平滑，首日销量作为初值。"""
    if not values:
        return 0.0
    alpha = min(1.0, max(1e-6, float(alpha)))
    level = float(values[0])
    for value in values[1:]:
        level += alpha * (float(value) - level)
    return level


def _weighted(values):
    recent = values[-7:]
    return sum(i * x for i, x in enumerate(recent, 1)) / (len(recent) * (len(recent) + 1) / 2)


def _sba(values):
    """Croston-SBA 分别平滑非零销量与销售间隔。"""
    size = interval = last = 0
    alpha = 0.15
    for day, qty in enumerate(values, 1):
        if qty <= 0:
            continue
        if last:
            size += alpha * (qty - size)
            interval += alpha * (day - last - interval)
        else:
            size, interval = qty, day
        last = day
    return (1 - alpha / 2) * size / interval if last else 0.0


def _weekly(values, horizon):
    """加法 Holt-Winters，使用前两周初始化周季节项和趋势。"""
    first = sum(values[:7]) / 7
    level = sum(values[7:14]) / 7
    trend = (level - first) / 7
    seasonal = [(values[i] - first + values[i + 7] - level) / 2 for i in range(7)]
    for i in range(14, len(values)):
        slot = i % 7
        previous = level
        level = 0.3 * (values[i] - seasonal[slot]) + 0.7 * (level + trend)
        trend += 0.1 * (level - previous - trend)
        seasonal[slot] += 0.2 * (values[i] - level - seasonal[slot])
    return sum(max(0, level + trend * (j + 1) + seasonal[(len(values) + j) % 7]) for j in range(horizon))


def forecast(values: list[float], lead: int, cycle: int) -> Forecast:
    """至少留两周训练，最多回测最近 28 个起点。平分时优先简单模型。"""
    horizon = max(1, lead)
    folds = min(28, len(values) - horizon - 13)
    models = {
        "ses": lambda v, h: exponential_smoothing(v) * h,
        "weighted": lambda v, h: _weighted(v) * h,
        "holt_winters": _weekly,
        "croston_sba": lambda v, h: _sba(v) * h,
    }
    best, error = "ses", None
    if folds >= 7 and any(values):
        errors = dict.fromkeys(models, 0.0)
        stop = len(values) - horizon + 1
        for cut in range(stop - folds, stop):
            history = values[:cut]
            actual = sum(values[cut : cut + horizon])
            for name, predict in models.items():
                errors[name] += (predict(history, horizon) - actual) ** 2
        best = min(errors, key=errors.get)
        error = math.sqrt(errors[best] / folds)
    predict = models[best]
    total = predict(values, cycle)
    return Forecast(best, total / cycle, predict(values, lead), total, error)
