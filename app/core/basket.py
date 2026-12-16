"""购物篮关联分析（增强版）。

在 Apriori 基础上增加：

1. 方向性指标
   - confidence(A → B) 与 confidence(B → A) 分开计算；
   - conviction、added value、direction gap；
   - 支持度与 lift 本身是对称的，不再用 lift 解释方向。

2. 三件套组合
   - max_len=3 时支持 A+B → C、A → B+C 等规则；
   - 候选生成按前缀分组，避免 L2 全量两两组合。

3. Top-K
   - 可按 lift / 置信度 / 增量毛利 / 方向差排序后取前 K 条。

4. 利润权重
   - 用每张小票的净数量、成交价和商品成本计算毛利；
   - 规则附带「后件商品在含前件小票中的实际毛利」和「相对独立基准的增量毛利」。

5. 复杂小票
   - 同一 SKU 多行会合并；
   - 退货/负数量按净数量处理，净数量 <= 0 的商品不进入篮子；
   - 折扣后的实际成交价用于毛利计算；
   - 跳过空订单、空 SKU。

兼容旧接口：build_baskets / count_support / find_frequent_itemsets /
mine_rules / lif_matrix 的原有参数和字段仍然保留。
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import combinations


@dataclass
class BasketProfile:
    """一张小票的净购买信息（用于利润和复杂小票分析）。"""

    order_id: str
    items: dict[str, float] = field(default_factory=dict)  # SKU -> 净数量
    prices: dict[str, float] = field(default_factory=dict)  # SKU -> 净均价
    revenue: dict[str, float] = field(default_factory=dict)
    profits: dict[str, float] = field(default_factory=dict)
    ts: str = ""
    total_revenue: float = 0.0
    total_profit: float = 0.0

    @property
    def item_count(self) -> int:
        return len(self.items)


@dataclass
class Rule:
    """一条关联规则 A → B。

    原有字段 support / confidence / lift 保留，新增字段都有默认值，
    旧调用方不需要修改。
    """

    antecedent: str
    consequent: str
    support: float
    confidence: float
    lift: float

    # 计数：n_ab 同时包含前件和后件；n_a / n_b 分别包含前件/后件
    n_ab: int = 0
    n_a: int = 0
    n_b: int = 0
    total: int = 0

    # 方向性指标
    confidence_reverse: float = 0.0
    conviction: float = 0.0
    conviction_reverse: float = 0.0
    added_value: float = 0.0
    added_value_reverse: float = 0.0
    direction_gap: float = 0.0

    # 统计显著性
    p_value: float = 1.0
    q_value: float = 1.0

    # 利润指标
    profit_consequent: float = 0.0  # 前件小票中，后件商品的实际毛利
    profit_incremental: float = 0.0  # 相对独立基准的增量毛利
    profit_per_basket: float = 0.0
    profit_lift: float = 0.0

    # Top-K 排序分（由 rank_by 决定）
    score: float = 0.0

    def __str__(self) -> str:
        return (
            f"{self.antecedent} → {self.consequent}  "
            f"support={self.support:.3f}  "
            f"confidence={self.confidence:.3f}  "
            f"reverse={self.confidence_reverse:.3f}  "
            f"lift={self.lift:.3f}"
        )


# =====================================================================
# 小票 -> 篮子
# =====================================================================
def build_baskets(records: list[dict]) -> list[set[str]]:
    """把交易明细整理成购物篮列表（兼容旧接口：只看是否购买）。"""
    grouped: dict[str, set[str]] = {}
    for row in records:
        order_id = row.get("order_id")
        sku_id = row.get("sku_id")
        if order_id is None or sku_id is None:
            continue
        sku = str(sku_id).strip()
        if not sku:
            continue
        grouped.setdefault(str(order_id), set()).add(sku)
    return [basket for basket in grouped.values() if basket]


def build_basket_profiles(
    records: list[dict],
    costs: dict[str, float] | None = None,
) -> list[BasketProfile]:
    """构建带数量、金额、毛利的复杂小票画像。

    处理规则：
      - 同一 order_id 的多行合并；
      - 同一 SKU 重复行合并数量、金额、毛利；
      - 负数量（退货）先冲减，净数量 <= 0 的商品不进入篮子；
      - 成交价优先使用 unit_price（已含折扣的净价）；
      - 成本从 costs 取，缺失按 0 处理。
    """
    costs = {str(k): float(v) for k, v in (costs or {}).items()}
    grouped: dict[str, dict] = {}

    for row in records:
        order_id = str(row.get("order_id") or "").strip()
        sku = str(row.get("sku_id") or "").strip()
        if not order_id or not sku:
            continue
        try:
            qty = float(row.get("qty", 1) or 0)
        except (TypeError, ValueError):
            continue
        if abs(qty) < 1e-12:
            continue
        try:
            unit_price = float(row.get("unit_price", 0) or 0)
        except (TypeError, ValueError):
            unit_price = 0.0
        cost = costs.get(sku, 0.0)

        bucket = grouped.setdefault(
            order_id,
            {"ts": "", "qty": defaultdict(float), "revenue": defaultdict(float), "profit": defaultdict(float)},
        )
        if not bucket["ts"] and row.get("ts"):
            bucket["ts"] = str(row["ts"])
        bucket["qty"][sku] += qty
        bucket["revenue"][sku] += qty * unit_price
        bucket["profit"][sku] += qty * (unit_price - cost)

    profiles: list[BasketProfile] = []
    for order_id, bucket in grouped.items():
        items: dict[str, float] = {}
        prices: dict[str, float] = {}
        revenue: dict[str, float] = {}
        profits: dict[str, float] = {}
        for sku, qty in bucket["qty"].items():
            if qty <= 1e-9:
                continue
            money = bucket["revenue"][sku]
            items[sku] = qty
            revenue[sku] = money
            prices[sku] = money / qty if qty else 0.0
            profits[sku] = bucket["profit"][sku]
        if not items:
            continue
        profiles.append(
            BasketProfile(
                order_id=order_id,
                items=items,
                prices=prices,
                revenue=revenue,
                profits=profits,
                ts=bucket["ts"],
                total_revenue=sum(revenue.values()),
                total_profit=sum(profits.values()),
            )
        )
    return profiles


def count_support(baskets: list[set[str]], itemset: frozenset[str]) -> float:
    """计算某个项集的支持度 = 包含该项集的篮子数 / 篮子总数。"""
    if not baskets:
        return 0.0
    hit = sum(1 for basket in baskets if itemset <= basket)
    return hit / len(baskets)


# =====================================================================
# 频繁项集
# =====================================================================
def _candidate_pairs(items: list[frozenset[str]]) -> set[frozenset[str]]:
    """由频繁 k-项集生成 (k+1)-项集候选。

    先按共享前缀分组，再做两两 join，避免对所有 L2 做 O(n²) 笛卡尔积。
    """
    groups: dict[tuple[str, ...], list[frozenset[str]]] = defaultdict(list)
    for itemset in items:
        ordered = tuple(sorted(itemset))
        groups[ordered[:-1]].append(itemset)

    current = set(items)
    candidates: set[frozenset[str]] = set()
    for group in groups.values():
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                union = group[i] | group[j]
                if len(union) != len(group[i]) + 1:
                    continue
                if all(
                    frozenset(sub) in current
                    for sub in combinations(union, len(union) - 1)
                ):
                    candidates.add(union)
    return candidates


def find_frequent_itemsets(
    baskets: list[set[str]],
    min_support: float,
    max_len: int = 2,
    min_count: int = 1,
) -> dict[frozenset[str], float]:
    """逐层找出频繁项集。

    min_count 是绝对共现次数下限，能过滤「支持度够但样本只有 1-2 单」的规则。
    """
    if not baskets or max_len < 1:
        return {}

    total = len(baskets)
    threshold = max(0.0, float(min_support)) - 1e-12
    min_count = max(1, int(min_count))

    counts: Counter[str] = Counter()
    for basket in baskets:
        counts.update(basket)

    frequent: dict[frozenset[str], float] = {}
    current: set[frozenset[str]] = set()
    for sku, count in counts.items():
        support = count / total
        if support >= threshold and count >= min_count:
            itemset = frozenset((sku,))
            frequent[itemset] = support
            current.add(itemset)

    k = 2
    while current and k <= max_len:
        # 二项集直接统计同单组合，避免生成全店商品的笛卡尔积。
        candidates = None
        if k > 2:
            candidates = _candidate_pairs(list(current))
            if not candidates:
                break
        eligible = set().union(*current)
        counts_k: Counter[tuple[str, ...]] = Counter()
        for basket in baskets:
            if len(basket) < k:
                continue
            ordered = sorted(basket & eligible)
            for combo in combinations(ordered, k):
                if candidates is None or frozenset(combo) in candidates:
                    counts_k[combo] += 1

        next_level: set[frozenset[str]] = set()
        for combo, count in counts_k.items():
            support = count / total
            if support >= threshold and count >= min_count:
                itemset = frozenset(combo)
                frequent[itemset] = support
                next_level.add(itemset)
        current = next_level
        k += 1

    return frequent


# =====================================================================
# 统计与方向性指标
# =====================================================================
def _conviction(confidence: float, consequent_support: float) -> float:
    if confidence >= 1.0 - 1e-12:
        return math.inf
    denominator = max(0.0, 1.0 - consequent_support)
    if denominator <= 1e-12:
        return math.inf
    return denominator / max(1e-12, 1.0 - confidence)


def _chi_square_p(n_ab: int, n_a: int, n_b: int, total: int) -> float:
    """2×2 卡方检验的近似 p 值（df=1）。小样本时只作为参考。"""
    if total <= 0 or n_a <= 0 or n_b <= 0:
        return 1.0
    n_00 = total - n_a - n_b + n_ab
    denominator = n_a * n_b * (total - n_a) * (total - n_b)
    if denominator <= 0:
        return 1.0
    numerator = n_ab * n_00 - (n_a - n_ab) * (n_b - n_ab)
    chi2 = total * numerator * numerator / denominator
    if chi2 <= 0:
        return 1.0
    return math.erfc(math.sqrt(chi2 / 2.0))


def _benjamini_hochberg(rules: list[Rule]) -> None:
    """对规则 p 值做 BH-FDR 校正，写入 q_value。"""
    if not rules:
        return
    ordered = sorted(enumerate(rules), key=lambda pair: pair[1].p_value)
    m = len(rules)
    running = 1.0
    for rank_from_end, (index, rule) in enumerate(reversed(ordered), start=1):
        rank = m - rank_from_end + 1
        q = min(1.0, rule.p_value * m / max(1, rank))
        running = min(running, q)
        rules[index].q_value = running


# =====================================================================
# 关联规则
# =====================================================================
def mine_rules(
    baskets: list[set[str]],
    min_support: float = 0.01,
    min_confidence: float = 0.3,
    only_positive: bool = False,
    max_len: int = 2,
    top_k: int | None = None,
    min_count: int = 1,
    profiles: list[BasketProfile] | None = None,
    rank_by: str = "lift",
    min_lift: float | None = None,
    min_direction_gap: float | None = None,
    only_profitable: bool = False,
) -> list[Rule]:
    """挖掘关联规则。

    新增参数
        max_len:       最大项集长度，3 表示支持三件套；
        top_k:         只返回排序后的前 K 条；None 表示不截断；
        min_count:     最小共现次数；
        profiles:      与 baskets 对齐的小票画像，用于利润指标；
        rank_by:       lift / confidence / profit / direction_gap；
        min_lift:      额外的最小 lift 过滤；
        min_direction_gap: 只保留 A→B 明显强于 B→A 的规则；
        only_profitable: 只保留增量毛利 > 0 的规则。

    默认参数保持旧行为：max_len=2、按 lift 降序、不截断。
    """
    if not baskets:
        return []

    frequent = find_frequent_itemsets(
        baskets,
        min_support=min_support,
        max_len=max_len,
        min_count=min_count,
    )
    if not frequent:
        return []

    total = len(baskets)
    profile_list = profiles if profiles is not None and len(profiles) == total else None
    profiles_by_sku: dict[str, list[BasketProfile]] = defaultdict(list)
    profit_totals: dict[str, float] = {}
    if profile_list is not None:
        for profile in profile_list:
            for sku in profile.items:
                profiles_by_sku[sku].append(profile)
            for sku, profit in profile.profits.items():
                profit_totals[sku] = profit_totals.get(sku, 0.0) + profit

    rules: list[Rule] = []
    for itemset, support_union in frequent.items():
        if len(itemset) < 2:
            continue
        n_ab = int(round(support_union * total))
        if n_ab < max(1, int(min_count)):
            continue
        for size in range(1, len(itemset)):
            for antecedent_tuple in combinations(itemset, size):
                antecedent = frozenset(antecedent_tuple)
                consequent = itemset - antecedent
                support_a = frequent.get(antecedent)
                support_b = frequent.get(consequent)
                if not support_a or not support_b:
                    continue
                confidence = support_union / support_a
                if confidence < min_confidence:
                    continue
                lift = confidence / support_b
                if only_positive and lift <= 1.0:
                    continue
                if min_lift is not None and lift < min_lift:
                    continue

                n_a = int(round(support_a * total))
                n_b = int(round(support_b * total))
                confidence_reverse = n_ab / n_b if n_b else 0.0
                gap = confidence - confidence_reverse
                if min_direction_gap is not None and gap < min_direction_gap:
                    continue

                conviction = _conviction(confidence, support_b)
                conviction_reverse = _conviction(confidence_reverse, support_a)
                added_value = confidence - support_b
                added_value_reverse = confidence_reverse - support_a
                p_value = _chi_square_p(n_ab, n_a, n_b, total)

                profit_actual = 0.0
                expected_profit = 0.0
                if profile_list is not None:
                    expected_profit = (n_a / total) * sum(
                        profit_totals.get(sku, 0.0) for sku in consequent
                    )
                    # 从前件中最少见的商品开始，保留原始小票的累加顺序。
                    matches = min((profiles_by_sku[sku] for sku in antecedent), key=len)
                    for profile in matches:
                        if len(antecedent) == 1 or antecedent <= profile.items.keys():
                            profit_actual += sum(
                                profile.profits.get(sku, 0.0) for sku in consequent
                            )
                profit_incremental = profit_actual - expected_profit
                if only_profitable and profit_incremental <= 0:
                    continue
                if expected_profit > 0:
                    profit_lift = profit_actual / expected_profit
                elif profit_actual > 0:
                    profit_lift = math.inf
                elif abs(profit_actual) < 1e-12:
                    profit_lift = 1.0
                else:
                    profit_lift = 0.0
                profit_per_basket = profit_actual / n_a if n_a else 0.0

                rules.append(
                    Rule(
                        antecedent=" + ".join(sorted(antecedent)),
                        consequent=" + ".join(sorted(consequent)),
                        support=support_union,
                        confidence=confidence,
                        lift=lift,
                        n_ab=n_ab,
                        n_a=n_a,
                        n_b=n_b,
                        total=total,
                        confidence_reverse=confidence_reverse,
                        conviction=conviction,
                        conviction_reverse=conviction_reverse,
                        added_value=added_value,
                        added_value_reverse=added_value_reverse,
                        direction_gap=gap,
                        p_value=p_value,
                        profit_consequent=profit_actual,
                        profit_incremental=profit_incremental,
                        profit_per_basket=profit_per_basket,
                        profit_lift=profit_lift,
                    )
                )

    _benjamini_hochberg(rules)

    def sort_key(rule: Rule) -> tuple[float, float, float]:
        if rank_by == "confidence":
            return (rule.confidence, rule.lift, rule.support)
        if rank_by == "profit":
            return (rule.profit_incremental, rule.lift, rule.confidence)
        if rank_by == "direction_gap":
            return (abs(rule.direction_gap), rule.lift, rule.confidence)
        return (rule.lift, rule.confidence, rule.support)

    rules.sort(key=sort_key, reverse=True)
    for rule in rules:
        rule.score = sort_key(rule)[0]
    if top_k is not None and int(top_k) > 0:
        rules = rules[: int(top_k)]
    return rules


# =====================================================================
# 热力图矩阵
# =====================================================================
def metric_matrix(
    rules: list[Rule],
    metric: str = "lift",
    top_n: int = 15,
) -> tuple[list[str], list[list[float]]]:
    """把单商品对规则整理成矩阵。

    metric:
        lift          对称，默认 1.0；
        confidence    A→B 的置信度，不对称；
        direction_gap A→B 与 B→A 的置信度差，不对称。
    """
    pair_rules = [
        r
        for r in rules
        if " + " not in r.antecedent and " + " not in r.consequent
    ]
    if not pair_rules:
        return [], []

    counter: Counter[str] = Counter()
    for rule in pair_rules:
        counter[rule.antecedent] += 1
        counter[rule.consequent] += 1

    labels = [name for name, _ in counter.most_common(max(1, top_n))]
    index = {name: i for i, name in enumerate(labels)}
    default = 1.0 if metric == "lift" else 0.0
    matrix = [[default for _ in labels] for _ in labels]
    for rule in pair_rules:
        i = index.get(rule.antecedent)
        j = index.get(rule.consequent)
        if i is None or j is None:
            continue
        if metric == "confidence":
            matrix[i][j] = rule.confidence
        elif metric == "direction_gap":
            matrix[i][j] = rule.direction_gap
        else:
            matrix[i][j] = rule.lift
    return labels, matrix


def lif_matrix(rules: list[Rule], top_n: int = 15):
    """兼容旧接口：返回 lift 矩阵。"""
    return metric_matrix(rules, metric="lift", top_n=top_n)
