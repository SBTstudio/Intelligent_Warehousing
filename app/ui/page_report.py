"""分析报告页。

对应需求：2.2.2 输出与展示一般性规定、2.2.3 模型调用一般性规定
工作项：M8 文字报告生成、M10 历史报告回看、M13 热点映射

五类报告：
    经营周报 / 滞销归因 / 陈列建议 / 换季推荐 / 热点映射

所有数字由算法层算好，本地模型只做文字解读；模型不可用时自动切换为
「基础统计模式」，页面顶部会显示提示条，不会白屏或崩溃。
"""

from __future__ import annotations

import json
import os
from datetime import date, datetime
from urllib.parse import quote_plus

from PySide6.QtCore import QTimer, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QWidget,
)

from app.branding import APP_NAME
from app.core import basket, classify, replenish
from app.db import schema
from app.llm import prompts, tasks, web_search
from app.llm.client import get_client
from app.ui.base_page import WorkPage
from app.ui.helpers import hint_label, pill, style_pill
from app.ui.worker import FunctionWorker
from app.version import APP_VERSION

REPORT_TYPES = [
    ("weekly", "经营周报"),
    ("slow", "滞销归因"),
    ("layout", "陈列建议"),
    ("seasonal", "换季推荐"),
    ("trend", "热点映射"),
]
REPORT_LABELS = dict(REPORT_TYPES)


class ReportPage(WorkPage):
    def __init__(self):
        super().__init__(
            "分析报告",
            "由本地大模型或第三方 OpenAI 兼容 API 把算法结果解读为经营建议。"
            "所有数值均来自算法层，模型只负责文字表达，不参与计算；"
            "模型不可用时自动降级为基础统计模式。",
        )
        self.setWindowTitle("分析报告")
        self._worker: FunctionWorker | None = None
        self._status_worker: FunctionWorker | None = None
        self._search_worker: FunctionWorker | None = None
        self._last_search_items: list[web_search.SearchItem] = []
        self._last_report: tuple[str, str, int] | None = None
        self._history: dict[str, tuple[str, int]] = {}

        top = QHBoxLayout()
        top.setSpacing(10)
        top.addWidget(QLabel("报告类型"))
        self.cb_type = QComboBox()
        for key, label in REPORT_TYPES:
            self.cb_type.addItem(label, key)
        self.cb_type.setMinimumWidth(140)
        self.cb_type.currentIndexChanged.connect(self._on_type_changed)
        top.addWidget(self.cb_type)

        self.btn_gen = QPushButton("生成报告")
        top.addWidget(self.btn_gen)
        self.btn_copy = QPushButton("复制全文")
        self.btn_copy.setProperty("variant", "ghost")
        top.addWidget(self.btn_copy)
        self.btn_save = QPushButton("保存到历史")
        self.btn_save.setProperty("variant", "ghost")
        self.btn_save.setEnabled(False)
        top.addWidget(self.btn_save)
        top.addStretch(1)
        self.status = pill("等待生成", "amber")
        self.status.setVisible(False)
        top.addWidget(self.status)
        self.body.addLayout(top)

        self.banner = QLabel("")
        self.banner.setObjectName("Banner")
        self.banner.setWordWrap(True)
        self.banner.setVisible(False)
        self.body.addWidget(self.banner)

        self.lbl_meta = hint_label("模型状态检测中…")
        self.body.addWidget(self.lbl_meta)

        self.trend_search = QWidget()
        trend_row = QHBoxLayout(self.trend_search)
        trend_row.setContentsMargins(0, 0, 0, 0)
        trend_row.setSpacing(8)
        self.ed_trend_query = QLineEdit()
        self.ed_trend_query.setPlaceholderText(
            "搜索最近联动消息，如：零食 联名 / 春节 礼盒；也可以直接粘贴新闻 URL"
        )
        trend_row.addWidget(self.ed_trend_query, 1)
        self.btn_trend_search = QPushButton("搜索最近联动消息")
        self.btn_trend_search.setProperty("variant", "ghost")
        trend_row.addWidget(self.btn_trend_search)
        self.btn_trend_paste = QPushButton("从剪贴板粘贴")
        self.btn_trend_paste.setProperty("variant", "ghost")
        trend_row.addWidget(self.btn_trend_paste)
        self.trend_search.setVisible(False)
        self.body.addWidget(self.trend_search)

        self.hot_input = QTextEdit()
        self.hot_input.setPlaceholderText(
            "把浏览器里的热点 / 联动消息标题、摘要粘贴到这里，"
            "再点「生成报告」，系统会映射到店内现有品类。"
        )
        self.hot_input.setMaximumHeight(76)
        self.hot_input.setVisible(False)
        self.body.addWidget(self.hot_input)

        self.text = QTextEdit()
        self.text.setReadOnly(True)
        self.text.setMinimumHeight(300)
        self.body.addWidget(self.text, 1)

        history_row = QHBoxLayout()
        history_row.addWidget(QLabel("历史报告"))
        self.cb_history = QComboBox()
        self.cb_history.setMinimumWidth(280)
        history_row.addWidget(self.cb_history)
        self.btn_load = QPushButton("载入")
        self.btn_load.setProperty("variant", "ghost")
        history_row.addWidget(self.btn_load)
        history_row.addStretch(1)
        self.body.addLayout(history_row)

        self.btn_trend_search.clicked.connect(self._search_trend)
        self.btn_trend_paste.clicked.connect(self._paste_trend)
        self.btn_gen.clicked.connect(self._run)
        self.btn_copy.clicked.connect(self._copy)
        self.btn_save.clicked.connect(self._save)
        self.btn_load.clicked.connect(self._load_history)
        self.cb_history.currentIndexChanged.connect(self._load_history)

        self._refresh_history()
        QTimer.singleShot(900, self._check_status)

    # ==========================================================
    def _on_type_changed(self, *args) -> None:
        is_trend = self.cb_type.currentData() == "trend"
        self.hot_input.setVisible(is_trend)
        self.trend_search.setVisible(is_trend)

    def _search_trend(self) -> None:
        if self._search_worker is not None and self._search_worker.isRunning():
            return
        query = self.ed_trend_query.text().strip() or "品牌联名 新品 零售"
        config = schema.get_config()
        enabled = str(config.get("web_search_enabled", "1")) == "1"
        client = get_client()
        base = (client.config.api_base_url or "").strip()
        is_url = query.startswith(("http://", "https://"))
        if is_url and (not enabled or not client.is_remote or "deepseek.com" not in base.lower()):
            QDesktopServices.openUrl(QUrl(query))
            style_pill(self.status, "已在浏览器打开链接", "blue")
            self.status.setVisible(True)
            self.lbl_meta.setText("当前未启用 DeepSeek 抓取，已用浏览器打开；可复制正文后粘贴。")
            return
        if not enabled or not client.is_remote or "deepseek.com" not in base.lower():
            self._open_browser_search(query)
            return
        api_key = (os.environ.get("SMARTWMS_API_KEY") or client.config.api_key or "").strip()
        if not api_key:
            if is_url:
                QDesktopServices.openUrl(QUrl(query))
                style_pill(self.status, "已在浏览器打开链接", "blue")
                self.status.setVisible(True)
                self.lbl_meta.setText("未配置 DeepSeek API Key，已用浏览器打开链接；可复制正文后粘贴。")
            else:
                self._open_browser_search(query, "未配置 DeepSeek API Key，已改用浏览器搜索。")
            return
        try:
            count = int(float(config.get("web_search_count", 6)))
        except (TypeError, ValueError):
            count = 6
        timeout = client.request_timeout

        self.btn_trend_search.setEnabled(False)
        self.btn_trend_search.setText("搜索中…")
        style_pill(
            self.status,
            "正在抓取网页…" if is_url else "正在搜索 DeepSeek 最近消息…",
            "blue",
        )
        self.status.setVisible(True)
        self.lbl_meta.setText("搜索词 / URL 只发送到 DeepSeek，不发送本地销售数据。")

        if is_url:
            self._search_worker = FunctionWorker(
                lambda: web_search.deepseek_fetch(
                    query,
                    api_key=api_key,
                    base_url=base,
                    timeout=timeout,
                )
            )
            self._search_worker.succeeded.connect(self._on_fetch_done)
            self._search_worker.failed.connect(self._on_search_failed)
        else:
            self._search_worker = FunctionWorker(
                lambda: web_search.deepseek_search(
                    query,
                    api_key=api_key,
                    base_url=base,
                    count=count,
                    timeout=timeout,
                )
            )
            self._search_worker.succeeded.connect(self._on_search_done)
            self._search_worker.failed.connect(self._on_search_failed)
        self._search_worker.start()

    def _open_browser_search(self, query: str, note: str = "") -> None:
        url = "https://www.bing.com/news/search?q=" + quote_plus(query)
        QDesktopServices.openUrl(QUrl(url))
        style_pill(self.status, "已打开浏览器搜索", "blue")
        self.status.setVisible(True)
        self.lbl_meta.setText(
            (note + " " if note else "")
            + "浏览器已打开搜索结果。把相关的联动/热点标题与摘要复制后，"
            "点「从剪贴板粘贴」或直接粘贴到下方文本框。"
        )

    def _on_fetch_done(self, page) -> None:
        self.btn_trend_search.setEnabled(True)
        self.btn_trend_search.setText("搜索最近联动消息")
        self._last_search_items = [
            web_search.SearchItem(
                title=page.title,
                url=page.url,
                snippet="",
                summary="",
                date="",
                site_name="",
            )
        ]
        text = web_search.format_fetch_context(page)
        if not text.strip():
            style_pill(self.status, "页面没有正文", "amber")
            self.status.setVisible(True)
            return
        self.hot_input.setPlainText(text)
        style_pill(self.status, "抓取完成", "green")
        self.status.setVisible(True)
        self.lbl_meta.setText(
            f"已抓取：{page.title}。确认正文后点「生成报告」进行品类映射。"
        )

    def _on_search_done(self, items) -> None:
        self.btn_trend_search.setEnabled(True)
        self.btn_trend_search.setText("搜索最近联动消息")
        self._last_search_items = list(items or [])
        if not items:
            style_pill(self.status, "没有搜到结果", "amber")
            self.status.setVisible(True)
            self.lbl_meta.setText("DeepSeek 搜索没有返回结果，可以换个关键词。")
            return
        self.hot_input.setPlainText(web_search.format_search_context(items))
        style_pill(self.status, f"找到 {len(items)} 条", "green")
        self.status.setVisible(True)
        self.lbl_meta.setText(
            f"DeepSeek 返回 {len(items)} 条结果，已填入下方文本框；"
            "确认内容后点「生成报告」进行品类映射。"
        )

    def _on_search_failed(self, message: str) -> None:
        self.btn_trend_search.setEnabled(True)
        self.btn_trend_search.setText("搜索最近联动消息")
        style_pill(self.status, "搜索失败", "red")
        self.status.setVisible(True)
        self.lbl_meta.setText(
            f"DeepSeek 搜索失败：{message}　可以改用浏览器搜索后粘贴。"
        )

    def _paste_trend(self) -> None:
        text = QApplication.clipboard().text().strip()
        if not text:
            style_pill(self.status, "剪贴板为空", "amber")
            self.status.setVisible(True)
            return
        self.hot_input.setPlainText(text)
        style_pill(self.status, "已粘贴剪贴板内容", "green")
        self.status.setVisible(True)

    def _check_status(self) -> None:
        def job():
            return tasks.health_check()

        self._status_worker = FunctionWorker(job)
        self._status_worker.succeeded.connect(self._apply_status)
        self._status_worker.failed.connect(
            lambda message: self.lbl_meta.setText(f"模型状态检测失败：{message}")
        )
        self._status_worker.start()

    def _apply_status(self, result) -> None:
        available, message = result
        client = get_client()
        prefix = "第三方 API" if client.is_remote else "本地模型"
        if available:
            self.lbl_meta.setText(message)
            style_pill(self.status, f"{prefix}在线", "green")
        else:
            self.lbl_meta.setText(message + "　（报告仍可生成，使用模板兜底）")
            style_pill(self.status, "基础统计模式", "amber")
        self.status.setVisible(True)

    # ==========================================================
    def _run(self) -> None:
        if self._worker is not None and self._worker.isRunning():
            return
        report_type = self.cb_type.currentData()
        trend_text = self.hot_input.toPlainText().strip()
        if report_type == "trend" and not trend_text:
            style_pill(self.status, "请先粘贴热点文本", "amber")
            self.status.setVisible(True)
            return

        records = schema.fetch_sales()
        if not records:
            style_pill(self.status, "数据库为空，请先导入数据", "amber")
            self.status.setVisible(True)
            self.lbl_meta.setText("没有销售记录，无法生成报告。请先在「数据导入」页载入示例数据。")
            return

        inventory = schema.fetch_inventory()
        products = schema.fetch_products()
        categories = sorted(
            {row.get("category") or "" for row in products if row.get("category")}
        )
        config = schema.get_config()
        lead_time = int(float(config.get("lead_time_days", "3")))
        service_level = float(config.get("service_level", "0.95"))
        replenish_days = int(float(config.get("replenish_days", "7")))
        slow_days = int(float(config.get("slow_turnover_days", "45")))
        min_support = float(config.get("min_support", "0.010"))
        month = date.today().month
        days = sorted(
            str(row.get("ts") or row.get("date") or "")[:10]
            for row in records
            if str(row.get("ts") or row.get("date") or "")
        )
        period = f"{days[0]} 至 {days[-1]}" if days else "本期"

        self.btn_gen.setEnabled(False)
        self.btn_gen.setText("生成中…")
        client = get_client()
        provider_name = "第三方 API" if client.is_remote else "本地模型"
        style_pill(self.status, f"正在请求{provider_name}…", "blue")
        self.status.setVisible(True)
        timeout = client.request_timeout
        self.lbl_meta.setText(
            f"{provider_name}最长等待 {timeout} 秒；若不可用会立即切换为基础统计模式。"
        )

        def job():
            profiles = classify.analyze(records, inventory, slow_turnover_days=slow_days)
            suggestions = replenish.build_all_suggestions(
                records,
                inventory,
                lead_time_days=lead_time,
                service_level=service_level,
                replenish_days=replenish_days,
            )
            rules = basket.mine_rules(
                basket.build_baskets(records),
                min_support=min_support,
                min_confidence=0.3,
                only_positive=True,
            )
            client.last_error = None
            if report_type == "weekly":
                payload, used = tasks.generate_report(
                    suggestions,
                    profiles,
                    rules,
                    period=period,
                    sample_size=len(records),
                )
            elif report_type == "slow":
                payload, used = tasks.analyze_slow_movers(profiles, days=90)
            elif report_type == "layout":
                payload, used = tasks.suggest_layout(rules)
            elif report_type == "seasonal":
                payload, used = tasks.recommend_seasonal(records, month, categories)
            else:
                payload, used = tasks.map_trend_to_sku(trend_text, categories)
            reason = client.degrade_reason() if client.is_remote and not used and client.last_error else ""
            return report_type, payload, used, len(records), len(profiles), reason

        self._worker = FunctionWorker(job)
        self._worker.succeeded.connect(self._render)
        self._worker.failed.connect(self._failed)
        self._worker.start()

    def shutdown(self) -> None:
        from app.ui.worker import stop_worker

        stop_worker(self._worker)
        stop_worker(self._status_worker)
        stop_worker(self._search_worker)

    # ==========================================================
    def _render(self, payload) -> None:
        report_type, result, used, sample_size, sku_count, reason = payload
        self.btn_gen.setEnabled(True)
        self.btn_gen.setText("生成报告")

        if isinstance(result, list):
            if report_type == "slow":
                if result:
                    body = "\n".join(
                        f"· {item.get('sku_id')}：原因 {item.get('reason')}；"
                        f"建议 {item.get('action')}；{item.get('note', '')}"
                        for item in result
                    )
                else:
                    body = "本周期没有需要归因的滞销 / 呆滞商品。"
            else:
                if result:
                    body = "\n".join(
                        f"· {item.get('keyword')} → {item.get('category')}"
                        f"（置信度 {item.get('confidence', 0):.2f}）：{item.get('reason', '')}"
                        for item in result
                    )
                else:
                    body = "未从热点文本中识别出与店内品类相关的机会。"
        else:
            body = str(result or "").strip()
            if not body:
                body = "模型没有返回内容，已切换为基础统计模式。"

        if report_type == "trend" and self._last_search_items:
            sources = "\n".join(
                f"- {item.title}：{item.url}"
                for item in self._last_search_items[:6]
            )
            body += "\n\n【搜索来源】\n" + sources

        if not used and "基础统计模式" not in body:
            body = prompts.DEGRADED_NOTICE + "\n\n" + body

        footer = (
            f"\n\n———\n"
            f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"分析样本：{sample_size} 条销售记录 / {sku_count} 个 SKU\n"
            f"报告类型：{REPORT_LABELS.get(report_type, report_type)}\n"
            "本结果仅为经营辅助建议，请结合门店实际情况判断。"
        )
        full_text = body + footer
        self.text.setPlainText(full_text)
        self._last_report = (report_type, full_text, sample_size)
        self.btn_save.setEnabled(True)

        client = get_client()
        provider_name = "第三方 API" if client.is_remote else "本地模型"
        if used:
            style_pill(self.status, f"生成完成 · {provider_name}", "green")
            self.banner.setVisible(False)
        else:
            style_pill(self.status, "生成完成 · 基础统计模式", "amber")
            self.banner.setText(
                reason or "本次未获得可用的模型解读，已使用基础统计。库存和补货计算不受影响。"
            )
            self.banner.setVisible(True)
        self.status.setVisible(True)
        self.lbl_meta.setText(
            f"本次使用 {sample_size} 条销售记录、{sku_count} 个 SKU；"
            "所有数字均由算法层计算，模型只负责文字解读。"
        )

    def _failed(self, message: str) -> None:
        self.btn_gen.setEnabled(True)
        self.btn_gen.setText("生成报告")
        style_pill(self.status, "生成失败", "red")
        self.status.setVisible(True)
        self.lbl_meta.setText(message)
        client = get_client()
        provider_name = "第三方 API" if client.is_remote else "Ollama"
        self.banner.setText(
            f"报告生成过程中出现异常，算法统计功能不受影响。请检查{provider_name}配置，"
            "或直接查看「库存与补货」页的表格结果。"
        )
        self.banner.setVisible(True)

    # ==========================================================
    def _save(self) -> None:
        if not self._last_report:
            return
        report_type, content, sample_size = self._last_report
        client = get_client()
        params = json.dumps(
            {
                "generated_by": client.provider,
                "app": APP_NAME,
                "version": APP_VERSION,
            },
            ensure_ascii=False,
        )
        try:
            schema.save_report(report_type, content, sample_size=sample_size, params=params)
        except Exception as exc:
            style_pill(self.status, "保存失败", "red")
            self.status.setVisible(True)
            self.lbl_meta.setText(f"写入数据库失败：{exc}")
            return
        style_pill(self.status, "已保存到历史报告", "green")
        self.status.setVisible(True)
        self._refresh_history()

    def _refresh_history(self) -> None:
        try:
            reports = schema.fetch_reports(limit=30)
        except Exception:
            reports = []
        self.cb_history.blockSignals(True)
        self.cb_history.clear()
        self._history.clear()
        for report in reports:
            label = (
                f"{report['generated_at'][:16]} · "
                f"{REPORT_LABELS.get(report['report_type'], report['report_type'])}"
            )
            self.cb_history.addItem(label, report["report_id"])
            self._history[str(report["report_id"])] = (
                report["content"],
                report["sample_size"],
            )
        self.cb_history.blockSignals(False)

    def _load_history(self, *args) -> None:
        report_id = self.cb_history.currentData()
        if report_id is None:
            return
        item = self._history.get(str(report_id))
        if not item:
            return
        content, sample_size = item
        self.text.setPlainText(content)
        self._last_report = ("history", content, sample_size)
        self.btn_save.setEnabled(True)
        style_pill(self.status, "已载入历史报告", "blue")
        self.status.setVisible(True)

    def _copy(self) -> None:
        QApplication.clipboard().setText(self.text.toPlainText())
        style_pill(self.status, "已复制到剪贴板", "blue")
        self.status.setVisible(True)

    def on_data_changed(self, source: str = "") -> None:
        style_pill(self.status, "数据已更新，可重新生成报告", "amber")
        self.status.setVisible(True)

    def on_show(self) -> None:
        if self._status_worker is not None and self._status_worker.isRunning():
            return
        self._check_status()

    def on_config_changed(self) -> None:
        if self._status_worker is not None and self._status_worker.isRunning():
            return
        self._check_status()
        style_pill(self.status, "模型配置已更新", "blue")
        self.status.setVisible(True)
