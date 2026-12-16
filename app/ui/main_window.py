"""主窗口：左侧导航 + 右侧页面切换 + 底部状态栏。"""

from __future__ import annotations

import contextlib

from PySide6.QtCore import QEasingCurve, QPoint, QPropertyAnimation, QSize, Qt, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from app.branding import APP_NAME, APP_NAME_EN
from app.db import schema
from app.llm import tasks
from app.llm.client import get_client
from app.paths import resource_path
from app.ui.appearance import CITIES, Landing, apply_mode, daylight
from app.ui.page_basket import BasketPage
from app.ui.page_cashier import CashierPage
from app.ui.page_home import HomePage
from app.ui.page_import import ImportPage
from app.ui.page_realtime import RealtimePage
from app.ui.page_replenish import ReplenishPage
from app.ui.page_report import ReportPage
from app.ui.page_settings import SettingsPage
from app.ui.theme import COLORS
from app.ui.widgets.paper_root import PaperRoot
from app.ui.worker import FunctionWorker, stop_worker
from app.version import APP_VERSION

VERSION = APP_VERSION
NAV_LABELS = [
    "营业总览",
    "收银台",
    "数据导入",
    "实时库存",
    "购物篮分析",
    "库存与补货",
    "分析报告",
    "参数配置",
]


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} · {APP_NAME_EN}")
        self.resize(1320, 840)
        self.setMinimumSize(1120, 740)

        icon_path = resource_path("assets", "app_icon.svg")
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

        central = PaperRoot()
        central.setObjectName("Root")
        self.workspace = central

        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addWidget(self._build_sidebar())

        self.stack = QStackedWidget()
        self.pages = [
            HomePage(),
            CashierPage(),
            ImportPage(),
            RealtimePage(),
            BasketPage(),
            ReplenishPage(),
            ReportPage(),
            SettingsPage(),
        ]
        for page in self.pages:
            self.stack.addWidget(page)
        layout.addWidget(self.stack, 1)

        self._build_statusbar()

        self.nav.currentRowChanged.connect(self._change_page)
        self.nav.setCurrentRow(0)

        self.home_page = self.pages[0]
        self.cashier_page = self.pages[1]
        self.import_page = self.pages[2]
        self.realtime_page = self.pages[3]
        self.basket_page = self.pages[4]
        self.replenish_page = self.pages[5]
        self.report_page = self.pages[6]
        self.settings_page = self.pages[7]

        self.home_page.navigate.connect(self._go_to)
        self.import_page.data_imported.connect(self._on_data_imported)
        self.realtime_page.data_changed.connect(self._on_data_imported)
        self.cashier_page.sale_completed.connect(self._on_sale_completed)
        self.settings_page.config_changed.connect(self._on_config_changed)

        shell = QWidget()
        self.setCentralWidget(shell)
        root = QVBoxLayout(shell)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        bar = QHBoxLayout()
        bar.setContentsMargins(20, 8, 20, 8)
        home = QPushButton("千斯仓储    /    首页")
        home.setProperty("variant", "ghost")
        home.clicked.connect(self.open_home)
        bar.addWidget(home)
        bar.addStretch()
        cfg = schema.get_config()
        self.mode = QComboBox()
        self.mode.addItems(["深色", "浅色", "自动"])
        self.mode.setCurrentText(cfg.get("appearance", "深色"))
        self.city = QComboBox()
        self.city.addItems(list(CITIES))
        self.city.setCurrentText(cfg.get("sun_city", "上海"))
        bar.addWidget(QLabel("外观"))
        bar.addWidget(self.mode)
        bar.addWidget(self.city)
        root.addLayout(bar)
        self.views = QStackedWidget()
        self.views.addWidget(Landing(self))
        self.views.addWidget(central)
        root.addWidget(self.views, 1)
        self.statusBar().hide()
        self.light = None
        self.set_mode()
        self.mode.currentTextChanged.connect(self.save_mode)
        self.city.currentTextChanged.connect(self.save_mode)
        self.clock = QTimer(self)
        self.clock.timeout.connect(self.set_mode)
        self.clock.start(30000)

        self._model_worker: FunctionWorker | None = None
        QTimer.singleShot(150, self._refresh_db_label)
        QTimer.singleShot(600, self._check_model)

    # ==========================================================
    def save_mode(self):
        schema.set_configs({"appearance": self.mode.currentText(), "sun_city": self.city.currentText()})
        self.set_mode()

    def set_mode(self):
        mode = self.mode.currentText()
        self.city.setVisible(mode == "自动")
        light = mode == "浅色" or (mode == "自动" and daylight(self.city.currentText()))
        if self.light != light:
            self.light = light
            apply_mode(self, light)

    def open_home(self):
        self.views.setCurrentIndex(0)
        self.statusBar().hide()

    def open_page(self, index):
        self.views.setCurrentIndex(1)
        self.statusBar().show()
        if self.nav.currentRow() == index:
            self._change_page(index)
        else:
            self.nav.setCurrentRow(index)

    def _build_sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(212)
        sidebar.setStyleSheet(f"QWidget#Sidebar {{ background: {COLORS['bg']}; border: none; }}")
        outer = QHBoxLayout(sidebar)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # 左侧黑色书脊：竖排品牌
        spine = QWidget()
        spine.setFixedWidth(54)
        spine.setStyleSheet("background: #101110; border: none;")
        spine_layout = QVBoxLayout(spine)
        spine_layout.setContentsMargins(0, 26, 0, 18)
        spine_layout.setSpacing(6)
        mark = QLabel("千\n斯")
        mark.setAlignment(Qt.AlignHCenter | Qt.AlignTop)
        mark.setStyleSheet(
            'color: #F5F5F0; font-family: "Songti SC","STSong","SimSun",serif;'
            "font-size: 25px; font-weight: 700; line-height: 1.3;"
        )
        spine_layout.addWidget(mark)
        tag = QLabel("仓\n储\n终\n端")
        tag.setAlignment(Qt.AlignHCenter | Qt.AlignTop)
        tag.setStyleSheet(
            'color: #8A8D88; font-family: "PingFang SC","Microsoft YaHei";'
            "font-size: 9px; line-height: 1.8; letter-spacing: 2px;"
        )
        spine_layout.addWidget(tag)
        spine_layout.addStretch(1)
        seal = QLabel("千")
        seal.setAlignment(Qt.AlignCenter)
        seal.setFixedSize(28, 28)
        seal.setStyleSheet(
            "color: #B01F14; border: 1px solid #B01F14;"
            'font-family: "Songti SC","STSong","SimSun",serif;'
            "font-size: 15px; background: transparent;"
        )
        spine_layout.addWidget(seal, 0, Qt.AlignHCenter)
        outer.addWidget(spine)

        # 纸面导航
        panel = QWidget()
        panel.setStyleSheet(f"background: {COLORS['bg']}; border: none;")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 22, 0, 16)
        layout.setSpacing(0)

        brand = QLabel(APP_NAME_EN)
        brand.setStyleSheet(
            'color: #F2F2F2; font-family: "DIN Condensed","Avenir Next Condensed",'
            '"Arial Narrow"; font-size: 24px; font-weight: 700;'
            "padding-left: 18px; letter-spacing: 2px; background: transparent;"
        )
        layout.addWidget(brand)
        subtitle = QLabel("仓储管理终端")
        subtitle.setStyleSheet(
            "color: #A6A6A6; font-size: 9px; padding-left: 19px;letter-spacing: 2px; background: transparent;"
        )
        layout.addWidget(subtitle)
        layout.addSpacing(16)

        self.nav = QListWidget()
        self.nav.setFocusPolicy(Qt.NoFocus)
        self.nav.setSpacing(0)
        english = [
            "COMMAND",
            "CASHIER",
            "INGEST",
            "INVENTORY",
            "BASKET",
            "SUPPLY",
            "REPORT",
            "CONFIG",
        ]
        for index, label in enumerate(NAV_LABELS, start=1):
            item = QListWidgetItem()
            item.setSizeHint(QSize(158, 54))
            self.nav.addItem(item)
            row = QWidget()
            row.setAttribute(Qt.WA_TransparentForMouseEvents, True)
            row.setAutoFillBackground(False)
            row.setStyleSheet("background: transparent;")
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(16, 6, 4, 6)
            row_layout.setSpacing(9)
            num = QLabel(f"{index:02d}")
            num.setFixedWidth(20)
            num.setStyleSheet("color: #14D0D0; font-family: Menlo, monospace; font-size: 8px;background: transparent;")
            text_col = QVBoxLayout()
            text_col.setContentsMargins(0, 0, 0, 0)
            text_col.setSpacing(0)
            cn = QLabel(label)
            cn.setStyleSheet("color: #F2F2F2; font-size: 12px; background: transparent;")
            en = QLabel(english[index - 1])
            en.setStyleSheet("color: #8A8D88; font-family: Menlo, monospace; font-size: 7px;background: transparent;")
            text_col.addWidget(cn)
            text_col.addWidget(en)
            row_layout.addWidget(num, 0, Qt.AlignTop)
            row_layout.addLayout(text_col, 1)
            self.nav.setItemWidget(item, row)
        layout.addWidget(self.nav, 1)

        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color: #B6B8B3; background: #B6B8B3; max-height: 1px;")
        layout.addWidget(line)

        foot = QLabel("LOCAL SQLITE\nNO CLOUD")
        foot.setStyleSheet(
            "color: #8A8D88; font-size: 8px; padding-left: 18px;"
            "line-height: 1.6; background: transparent; letter-spacing: 1px;"
        )
        layout.addWidget(foot)
        outer.addWidget(panel, 1)
        return sidebar

    def _build_statusbar(self) -> None:
        bar = QStatusBar()
        self.setStatusBar(bar)
        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("padding-left: 8px; color: #A6A6A6;")
        bar.addWidget(self.status_label, 1)

        self.db_label = QLabel("数据库：未初始化")
        self.db_label.setStyleSheet("color: #A6A6A6; padding-right: 14px;")
        bar.addPermanentWidget(self.db_label)

        self.model_label = QLabel("模型：检测中…")
        self.model_label.setStyleSheet("color: #A6A6A6; padding-right: 10px;")
        bar.addPermanentWidget(self.model_label)

    # ==========================================================
    def _go_to(self, key: str) -> None:
        mapping = {
            "home": 0,
            "cashier": 1,
            "import": 2,
            "realtime": 3,
            "basket": 4,
            "replenish": 5,
            "report": 6,
            "settings": 7,
        }
        index = mapping.get(key)
        if index is not None:
            self.nav.setCurrentRow(index)

    def _on_sale_completed(self, order_id: str) -> None:
        self._on_data_imported("cashier")
        self.status_label.setText(f"收银完成：{order_id}，库存与分析数据已更新")

    # ==========================================================
    def _change_page(self, index: int) -> None:
        if not 0 <= index < len(self.pages):
            return
        self.stack.setCurrentIndex(index)
        page = self.pages[index]
        if hasattr(self, "views"):
            self.slide = QPropertyAnimation(page, b"pos")
            self.slide.setStartValue(QPoint(36, 0))
            self.slide.setEndValue(QPoint(0, 0))
            self.slide.setEasingCurve(QEasingCurve.OutCubic)
            self.slide.setDuration(280)
            self.slide.start()
        on_show = getattr(page, "on_show", None)
        if callable(on_show):
            on_show()
        self._refresh_db_label()

    def _on_data_imported(self, kind: str) -> None:
        for page in self.pages:
            handler = getattr(page, "on_data_changed", None)
            if callable(handler) and page is not self.import_page:
                with contextlib.suppress(Exception):
                    handler(kind)
        self._refresh_db_label()
        self.status_label.setText("数据已更新，可以到分析页面查看结果")

    def _on_config_changed(self) -> None:
        self.replenish_page.on_config_changed()
        self.report_page.on_config_changed()
        self.status_label.setText("参数已保存，补货与分类结果将在下次计算时生效")

    def _refresh_db_label(self) -> None:
        try:
            stats = schema.db_stats()
            self.db_label.setText(
                f"数据库 {stats['size_mb']} MB · 明细 {stats['transaction_items']:,} 行"
                f" · 库存流水 {stats.get('inventory_events', 0):,} 条"
            )
            self.db_label.setToolTip(f"{schema.DB_PATH}\n跨度 {stats['span_days']} 天，商品 {stats['products']} 个")
        except Exception:
            self.db_label.setText("数据库：读取失败")

    def _check_model(self) -> None:
        if self._model_worker is not None and self._model_worker.isRunning():
            return

        def job():
            return tasks.health_check()

        self._model_worker = FunctionWorker(job)
        self._model_worker.succeeded.connect(self._apply_model_status)
        self._model_worker.failed.connect(lambda message: self.model_label.setText(f"模型：检测失败（{message}）"))
        self._model_worker.start()

    def closeEvent(self, event) -> None:  # noqa: N802 - Qt 接口
        for page in self.pages:
            shutdown = getattr(page, "shutdown", None)
            if callable(shutdown):
                shutdown()
        stop_worker(self._model_worker)
        super().closeEvent(event)

    def _apply_model_status(self, result) -> None:
        available, message = result
        client = get_client()
        prefix = "第三方 API" if client.is_remote else "本地模型"
        if available:
            self.model_label.setText(f"{prefix}：在线")
            self.model_label.setStyleSheet(f"color: {COLORS['green']}; padding-right: 10px; font-weight: 600;")
            self.model_label.setToolTip(message)
        else:
            self.model_label.setText(f"{prefix}：不可用 · 统计模式")
            self.model_label.setStyleSheet(f"color: {COLORS['amber']}; padding-right: 10px; font-weight: 600;")
            self.model_label.setToolTip(message)
