"""购物篮分析页（增强版）。

展示方向性指标、三件套、Top-K、利润权重；
表格默认按 lift 排序，也可以切换为按 A→B 置信度、增量毛利或方向差排序。
"""

from __future__ import annotations

import math
import time

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QSplitter,
    QTableWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.core import basket
from app.db import schema
from app.ui.base_page import WorkPage
from app.ui.helpers import fill_table, hint_label, pill, setup_table, style_pill
from app.ui.worker import FunctionWorker

RANK_CHOICES = [
    ("按 lift 排序", "lift"),
    ("按 A→B 置信度", "confidence"),
    ("按增量毛利", "profit"),
    ("按方向差", "direction_gap"),
]

METRIC_HELP = """购物篮指标说明

一、支持度 Support
公式：support(A,B) = 同时含 A 和 B 的小票数 / 总小票数

含义：这个组合有多常见。
例：10,000 张小票中，300 张同时有 A 和 B，支持度 = 3%。

注意：支持度是对称的。
support(A,B) = support(B,A)

支持度低不代表关系弱，可能只是商品本身低频；
支持度高也不代表关系强，可能只是两个商品都很热门。

二、置信度 Confidence
公式：confidence(A→B) = 同时含 A 和 B 的小票数 / 含 A 的小票数

含义：买了 A 的人里，有多大比例也买了 B。
它回答的是“买 A 的人顺带买 B 的概率”。

注意：置信度有方向。
confidence(A→B) 和 confidence(B→A) 通常不一样。

例：
A 出现在 1,000 张小票中，B 出现在 2,000 张中，
A、B 同时出现 300 张：
confidence(A→B) = 300 / 1,000 = 30%
confidence(B→A) = 300 / 2,000 = 15%

三、提升度 Lift
公式：lift(A,B) = confidence(A→B) / support(B)
             = 同时含 A、B 的小票数 × 总小票数
               /（含 A 的小票数 × 含 B 的小票数）

含义：买 A 的人买 B 的概率，是普通人买 B 概率的多少倍。

lift > 1：正向连带；
lift = 1：相互独立；
lift < 1：负相关，可能是替代关系。

例：上面的数据 lift = 0.30 / 0.20 = 1.5，
表示买 A 的人买 B 的概率是普通人的 1.5 倍。

注意：lift 是对称的。
lift(A,B) = lift(B,A)

所以 lift 只能说明“关联强不强”，不能说明“谁带动谁”。

四、方向差
direction_gap = confidence(A→B) - confidence(B→A)

正数：A → B 更强；
负数：B → A 更强。

五、结论
看组合常不常见：支持度；
看买了 A 后买 B 的概率：A→B 置信度；
看关联是否超过随机水平：提升度；
看谁带动谁：比较两个方向的置信度 / 方向差。
"""



class BasketPage(WorkPage):
    def __init__(self):
        super().__init__(
            "购物篮分析",
            "从复杂小票里挖掘商品关联：支持方向性置信度、三件套、Top-K 与利润权重。"
            "lift > 1 表示正向关联；方向强弱看 A→B 与 B→A 的置信度差。",
        )
        self.setWindowTitle("购物篮分析")
        self._worker: FunctionWorker | None = None
        self._chart = None
        self._last_rules: list[basket.Rule] = []

        controls = QHBoxLayout()
        controls.setSpacing(8)
        controls.addWidget(QLabel("最小支持度"))
        self.sp_support = QDoubleSpinBox()
        self.sp_support.setRange(0.001, 0.500)
        self.sp_support.setSingleStep(0.005)
        self.sp_support.setDecimals(3)
        self.sp_support.setValue(0.010)
        self.sp_support.setFixedWidth(92)
        self.sp_support.setToolTip("低于该支持度的商品组合会被当作噪声剪掉")
        controls.addWidget(self.sp_support)

        controls.addWidget(QLabel("最小共现"))
        self.sp_count = QSpinBox()
        self.sp_count.setRange(1, 100000)
        self.sp_count.setValue(2)
        self.sp_count.setFixedWidth(78)
        self.sp_count.setToolTip("至少同时出现在多少张小票中，过滤小样本假规则")
        controls.addWidget(self.sp_count)

        controls.addWidget(QLabel("最小置信度"))
        self.sp_confidence = QDoubleSpinBox()
        self.sp_confidence.setRange(0.01, 1.0)
        self.sp_confidence.setSingleStep(0.05)
        self.sp_confidence.setDecimals(2)
        self.sp_confidence.setValue(0.30)
        self.sp_confidence.setFixedWidth(82)
        controls.addWidget(self.sp_confidence)

        controls.addWidget(QLabel("最多"))
        self.cb_maxlen = QComboBox()
        self.cb_maxlen.addItem("2 项组合", 2)
        self.cb_maxlen.addItem("3 项组合", 3)
        self.cb_maxlen.setCurrentIndex(1)
        controls.addWidget(self.cb_maxlen)

        controls.addWidget(QLabel("Top K"))
        self.sp_topk = QSpinBox()
        self.sp_topk.setRange(0, 5000)
        self.sp_topk.setValue(100)
        self.sp_topk.setFixedWidth(82)
        self.sp_topk.setSpecialValueText("全部")
        self.sp_topk.setToolTip("0 表示不截断；建议 100-300")
        controls.addWidget(self.sp_topk)
        controls.addStretch(1)
        self.body.addLayout(controls)

        controls2 = QHBoxLayout()
        controls2.setSpacing(8)
        controls2.addWidget(QLabel("排序"))
        self.cb_rank = QComboBox()
        for label, value in RANK_CHOICES:
            self.cb_rank.addItem(label, value)
        controls2.addWidget(self.cb_rank)
        self.cb_positive = QCheckBox("只看正向连带（lift > 1）")
        self.cb_positive.setChecked(True)
        controls2.addWidget(self.cb_positive)
        self.btn_help = QPushButton("指标说明")
        self.btn_help.setProperty("variant", "ghost")
        controls2.addWidget(self.btn_help)
        self.btn_run = QPushButton("开始分析")
        controls2.addWidget(self.btn_run)
        controls2.addStretch(1)
        self.status = pill("等待分析", "amber")
        self.status.setVisible(False)
        controls2.addWidget(self.status)
        self.body.addLayout(controls2)

        self.lbl_meta = hint_label(
            "复杂小票会按订单合并；退货按净数量冲减；利润 =（成交价 - 成本）× 数量。"
        )
        self.lbl_meta.setWordWrap(True)
        self.body.addWidget(self.lbl_meta)

        self.splitter = QSplitter(Qt.Vertical)
        self.table = QTableWidget()
        setup_table(
            self.table,
            [
                "SKU A",
                "商品 A",
                "SKU B",
                "商品 B",
                "共现",
                "支持度",
                "A→B 置信度",
                "B→A 置信度",
                "方向差",
                "提升度",
                "确信度",
                "增量毛利",
                "q 值",
                "判断",
            ],
            {
                0: 70,
                1: 110,
                2: 70,
                3: 110,
                4: 55,
                5: 70,
                6: 88,
                7: 88,
                8: 70,
                9: 70,
                10: 70,
                11: 88,
                12: 70,
            },
        )
        self.splitter.addWidget(self.table)

        self.chart_holder = QWidget()
        self.chart_layout = QVBoxLayout(self.chart_holder)
        self.chart_layout.setContentsMargins(0, 0, 0, 0)
        self.chart_holder.setVisible(False)
        self.splitter.addWidget(self.chart_holder)
        self.splitter.setSizes([430, 250])
        self.body.addWidget(self.splitter, 1)

        self.btn_run.clicked.connect(self._run)
        self.btn_help.clicked.connect(self._show_metric_help)
        self._set_header_tooltips()
        self._load_config()

    def _set_header_tooltips(self) -> None:
        tips = {
            "支持度": "同时包含 A 和 B 的小票数 / 总小票数；越大表示组合越常见。",
            "A→B 置信度": "买了 A 的人里也买 B 的比例：同时含 A、B 的小票数 / 含 A 的小票数。",
            "B→A 置信度": "买了 B 的人里也买 A 的比例：同时含 A、B 的小票数 / 含 B 的小票数。",
            "方向差": "A→B 置信度减去 B→A 置信度；正数表示 A 带动 B 更强。",
            "提升度": "A→B 置信度 / B 的支持度；>1 正向关联，=1 独立，<1 负相关。",
            "确信度": "Conviction：A 对 B 的蕴含强度，置信度越接近 1 越大。",
            "增量毛利": "含 A 的小票中 B 的实际毛利，减去独立购买基准下的预期毛利。",
            "q 值": "对 p 值做 BH-FDR 多重检验校正后的显著性；越小越可信。",
        }
        for column in range(self.table.columnCount()):
            item = self.table.horizontalHeaderItem(column)
            if item is not None and item.text() in tips:
                item.setToolTip(tips[item.text()])

    def _show_metric_help(self) -> None:
        dialog = QDialog(self)
        dialog.setWindowTitle("购物篮指标说明")
        dialog.resize(760, 620)
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(16, 14, 16, 14)
        title = QLabel("支持度 / 置信度 / 提升度")
        title.setStyleSheet("font-size: 18px; font-weight: 700;")
        layout.addWidget(title)
        text = QTextEdit()
        text.setReadOnly(True)
        text.setPlainText(METRIC_HELP)
        layout.addWidget(text, 1)
        close = QPushButton("知道了")
        close.clicked.connect(dialog.accept)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(close)
        layout.addLayout(row)
        dialog.exec()

    # ==========================================================
    def _load_config(self) -> None:
        try:
            config = schema.get_config()
            self.sp_support.setValue(float(config.get("min_support", "0.010")))
        except Exception:
            pass

    def _run(self) -> None:
        if self._worker is not None and self._worker.isRunning():
            return
        all_records = schema.fetch_sales()
        active_products = schema.fetch_products()
        active_skus = {row["sku_id"] for row in active_products}
        records = [
            row for row in all_records if str(row.get("sku_id", "")) in active_skus
        ]
        if not records:
            style_pill(self.status, "数据库为空，请先导入数据", "amber")
            self.status.setVisible(True)
            self.lbl_meta.setText(
                "没有读到销售明细。请到「数据导入」页点击「一键载入示例数据」。"
            )
            return

        min_support = self.sp_support.value()
        min_confidence = self.sp_confidence.value()
        min_count = self.sp_count.value()
        max_len = int(self.cb_maxlen.currentData())
        top_k_value = self.sp_topk.value()
        top_k = top_k_value if top_k_value > 0 else None
        only_positive = self.cb_positive.isChecked()
        rank_by = str(self.cb_rank.currentData())
        all_products = {
            row["sku_id"]: (row.get("sku_name") or row["sku_id"])
            for row in schema.fetch_products(include_inactive=True)
        }
        costs = {
            row["sku_id"]: float(row.get("cost", 0) or 0)
            for row in active_products
        }

        self.btn_run.setEnabled(False)
        self.btn_run.setText("分析中…")
        style_pill(self.status, "正在合并小票并挖掘规则…", "blue")
        self.status.setVisible(True)

        def job():
            started = time.perf_counter()
            profiles = basket.build_basket_profiles(records, costs)
            baskets = [set(p.items) for p in profiles]
            rules = basket.mine_rules(
                baskets,
                min_support=min_support,
                min_confidence=min_confidence,
                only_positive=only_positive,
                max_len=max_len,
                top_k=top_k,
                min_count=min_count,
                profiles=profiles,
                rank_by=rank_by,
            )
            elapsed = time.perf_counter() - started
            return rules, len(profiles), elapsed, all_products

        self._worker = FunctionWorker(job)
        self._worker.succeeded.connect(self._render)
        self._worker.failed.connect(self._failed)
        self._worker.start()

    def shutdown(self) -> None:
        from app.ui.worker import stop_worker

        stop_worker(self._worker)

    # ==========================================================
    def _display_items(self, value: str, products: dict[str, str]) -> str:
        return " + ".join(
            products.get(sku, sku) for sku in value.split(" + ") if sku
        )

    @staticmethod
    def _fmt_optional(value: float, digits: int = 3) -> str:
        if math.isinf(value):
            return "∞"
        return f"{value:.{digits}f}"

    def _render(self, payload) -> None:
        rules, basket_count, elapsed, products = payload
        self._last_rules = rules
        self.btn_run.setEnabled(True)
        self.btn_run.setText("开始分析")

        rows = []
        positive = 0
        row_colors = {}
        for index, rule in enumerate(rules[:500]):
            if rule.lift > 1:
                positive += 1
            if rule.lift >= 3 and rule.direction_gap > 0:
                strength = "强 A→B"
            elif rule.lift > 1 and rule.direction_gap > 0:
                strength = "正向 A→B"
            elif rule.lift > 1 and rule.direction_gap < 0:
                strength = "反向更强"
            elif rule.lift > 1:
                strength = "正向"
            else:
                strength = "弱/负向"

            if rule.lift >= 3 and rule.direction_gap > 0:
                row_colors[index] = ("#E1F5EE", "#0B5542")

            q_text = "—"
            if rule.q_value < 0.001:
                q_text = "<0.001"
            elif rule.q_value < 1.0:
                q_text = f"{rule.q_value:.3f}"

            rows.append(
                [
                    rule.antecedent,
                    self._display_items(rule.antecedent, products),
                    rule.consequent,
                    self._display_items(rule.consequent, products),
                    str(rule.n_ab),
                    f"{rule.support:.3f}",
                    f"{rule.confidence:.3f}",
                    f"{rule.confidence_reverse:.3f}",
                    f"{rule.direction_gap:+.3f}",
                    f"{rule.lift:.3f}",
                    self._fmt_optional(rule.conviction),
                    f"{rule.profit_incremental:+.2f}",
                    q_text,
                    strength,
                ]
            )

        fill_table(
            self.table,
            rows,
            numeric_columns={4, 5, 6, 7, 8, 9, 10, 11, 12},
            row_colors=row_colors,
            bold_columns={9, 11},
        )

        if rules:
            style_pill(
                self.status,
                f"完成 · {len(rules)} 条规则 · 正向 {positive} 条",
                "green",
            )
            top_text = "全部" if self.sp_topk.value() == 0 else f"Top {self.sp_topk.value()}"
            self.lbl_meta.setText(
                f"小票 {basket_count} 张　最多 {self.cb_maxlen.currentData()} 项　"
                f"共现 ≥ {self.sp_count.value()}　{top_text}　"
                f"排序：{self.cb_rank.currentText()}　耗时 {elapsed:.2f} 秒"
                + ("　仅显示前 500 条" if len(rules) > 500 else "")
            )
            self._draw_chart(rules, products)
        else:
            style_pill(self.status, "没有挖掘出规则", "amber")
            self.lbl_meta.setText(
                "当前支持度 / 共现次数 / 置信度下没有关联规则。"
                "可以尝试降低最小支持度或最小共现次数，或导入更多小票。"
            )
            if self._chart is not None:
                self._chart.draw_empty("暂无符合条件的关联规则")
                self.chart_holder.setVisible(True)
        self.status.setVisible(True)

    def _draw_chart(self, rules, products) -> None:
        if self._chart is None:
            from app.ui.widgets.chart_view import ChartCanvas

            self._chart = ChartCanvas(self, width=9.0, height=2.8)
            self.chart_layout.addWidget(self._chart)
        labels, matrix = basket.metric_matrix(rules, metric="lift", top_n=10)
        display = [products.get(label, label) for label in labels]
        display = [name[:7] + "…" if len(name) > 8 else name for name in display]
        self._chart.draw_heatmap(matrix, display)
        self.chart_holder.setMinimumHeight(220)
        self.chart_holder.setVisible(True)
        self.splitter.setSizes([420, 250])

    def _failed(self, message: str) -> None:
        self.btn_run.setEnabled(True)
        self.btn_run.setText("开始分析")
        style_pill(self.status, "分析失败", "red")
        self.status.setVisible(True)
        self.lbl_meta.setText(message)

    def on_data_changed(self, source: str = "") -> None:
        style_pill(self.status, "数据已更新，点击开始分析", "amber")
        self.status.setVisible(True)
        self.lbl_meta.setText("检测到新的导入数据，重新分析即可看到最新规则。")
