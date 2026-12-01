"""首页 / 精简版使用指南。

首页提供营业入口（收银台、实时库存、数据导入）和一份可随时打开的精简指南。
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QProgressDialog,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.branding import APP_NAME
from app.core import realtime, updater
from app.db import schema
from app.ui.base_page import WorkPage
from app.ui.helpers import hint_label
from app.ui.theme import COLORS
from app.ui.worker import FunctionWorker, stop_worker
from app.version import APP_VERSION

GUIDE_TEXT = f"""{APP_NAME} · 精简版使用指南

一、第一次使用
1. 双击「安装环境.bat」安装依赖，双击「run.bat」启动。
2. 没有数据时，到「数据导入」点「一键载入示例数据」。
3. 要导入自己的数据：在「数据导入」下载中文空白模板，填好后选择文件导入。

二、商品与库存
1. 打开「实时库存」。
2. 填写商品编号、名称、品类、进价、售价、库存，点「保存 / 更新商品」。
3. 表格里可以直接点「卖出 1」「补货 1」。
4. 每次变动都会记录时间戳；「变动记录」可以回看。

三、营业收银
1. 打开「收银台」。
2. 在顶部输入 SKU、商品名或条码，按回车加入当前小票。
3. 同一张小票可以连续加多种商品；同一 SKU 会合并数量。
4. 点「结账」，生成一个完整订单（一个订单号、多条商品明细）。
5. 库存不足时不会结账，也不会产生半张订单。

四、补货与报告
1. 「库存与补货」：查看安全库存、补货点、建议补货日和畅销/滞销。
2. 「分析报告」：生成经营周报、滞销归因、陈列建议、换季推荐。
3. 默认使用本地 Ollama；也可以在「参数配置」切换第三方 OpenAI 兼容 API。

五、数据安全
1. 数据保存在本机 SQLite；安装包版本在用户数据目录。
2. 「参数配置」可以备份数据库。
3. 第三方 API 只接收聚合摘要，不上传原始 CSV；默认本地模式不联网。

六、条码枪 / NFC
「收银台」和「实时库存」的输入框已经走统一接口；
后续接硬件时，在程序启动处注册解析器即可：

    from app.core import realtime
    realtime.register_code_resolver("barcode", resolve_barcode)

更完整的说明见 docs/用户手册.md。
"""


class DownloadWorker(QThread):
    progress = Signal(int, int)
    succeeded = Signal(str)
    failed = Signal(str)

    def __init__(self, info: updater.UpdateInfo, parent=None):
        super().__init__(parent)
        self.info = info
        self._cancelled = False

    def cancel(self) -> None:
        self._cancelled = True

    def run(self) -> None:  # noqa: D401
        try:
            path = updater.download_update(
                self.info,
                progress=lambda done, total: self.progress.emit(done, total),
                cancel_check=lambda: self._cancelled,
            )
        except updater.UpdateCancelled:
            self.failed.emit("已取消下载")
        except Exception as exc:
            self.failed.emit(str(exc))
        else:
            self.succeeded.emit(str(path))


class GuideDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("精简版使用指南")
        self.resize(760, 640)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)

        title = QLabel("精简版使用指南")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        text = QTextEdit()
        text.setReadOnly(True)
        text.setPlainText(GUIDE_TEXT)
        layout.addWidget(text, 1)

        close = QPushButton("知道了")
        close.clicked.connect(self.accept)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(close)
        layout.addLayout(row)


class HomePage(WorkPage):
    navigate = Signal(str)

    def __init__(self):
        super().__init__("", "")
        self.setWindowTitle("首页")

        # ---------- 报头 ----------
        hero = QWidget()
        hero.setStyleSheet("QWidget { background: transparent; }")
        hero_row = QHBoxLayout(hero)
        hero_row.setContentsMargins(0, 4, 0, 10)
        hero_row.setSpacing(20)

        left = QVBoxLayout()
        left.setSpacing(3)
        micro = QLabel("OPERATIONS OVERVIEW / 今日营业")
        micro.setObjectName("MicroLabel")
        left.addWidget(micro)
        title = QLabel("今日营业")
        title.setObjectName("DisplayTitle")
        title.setStyleSheet(
            'font-family: "Songti SC","STSong","SimSun",serif;'
            "font-size: 46px; font-weight: 700; color: #F2F2F2;"
        )
        left.addWidget(title)
        en = QLabel("QIANSI WAREHOUSE TERMINAL")
        en.setObjectName("MicroLabel")
        left.addWidget(en)
        rule = QFrame()
        rule.setFixedSize(64, 3)
        rule.setStyleSheet(f"background: {COLORS['cyan']}; border: none;")
        left.addWidget(rule)
        sub = QLabel("收银、建档、补货、分析，都在一个软件里完成。")
        sub.setStyleSheet(f"color: {COLORS['muted']}; font-size: 12px;")
        left.addWidget(sub)
        hero_row.addLayout(left, 1)

        right = QVBoxLayout()
        right.setAlignment(Qt.AlignRight | Qt.AlignTop)
        watermark = QLabel("QIANSI")
        watermark.setStyleSheet(
            'color: #2A2D31; font-family: "DIN Condensed","Avenir Next Condensed";'
            "font-size: 58px; font-weight: 700; letter-spacing: 3px;"
        )
        right.addWidget(watermark, 0, Qt.AlignRight)
        seal = QLabel("千")
        seal.setObjectName("Seal")
        seal.setAlignment(Qt.AlignCenter)
        seal.setFixedSize(34, 34)
        seal.setStyleSheet(
            "color: #B01F14; border: 2px solid #B01F14;"
            'font-family: "Songti SC","STSong","SimSun",serif; font-size: 18px;'
            "background: transparent;"
        )
        right.addWidget(seal, 0, Qt.AlignRight)
        hero_row.addLayout(right, 0)
        self.body.addWidget(hero)

        # ---------- 数据条（不做卡片） ----------
        strip = QWidget()
        strip.setObjectName("DataStrip")
        strip.setStyleSheet(
            "QWidget#DataStrip { background: transparent;"
            " border-top: 1px solid #3C3C3C; border-bottom: 1px solid #3C3C3C; }"
        )
        strip_row = QHBoxLayout(strip)
        strip_row.setContentsMargins(0, 10, 0, 10)
        strip_row.setSpacing(0)
        self.val_products = self._data_cell(strip_row, "01 / PRODUCTS", "商品", "0")
        self.val_stock = self._data_cell(strip_row, "02 / STOCK", "库存", "0")
        self.val_orders = self._data_cell(strip_row, "03 / ORDERS", "订单", "0")
        self.val_events = self._data_cell(strip_row, "04 / SIGNAL", "库存变动", "0")
        self.body.addWidget(strip)

        # ---------- 操作 ----------
        actions = QHBoxLayout()
        actions.setSpacing(8)
        btn_cashier = QPushButton("打开收银台")
        btn_realtime = QPushButton("实时库存")
        btn_realtime.setProperty("variant", "ghost")
        btn_import = QPushButton("导入数据")
        btn_import.setProperty("variant", "ghost")
        btn_guide = QPushButton("使用指南")
        btn_guide.setProperty("variant", "ghost")
        self.btn_update = QPushButton("检查更新")
        self.btn_update.setProperty("variant", "ghost")
        for button in (btn_cashier, btn_realtime, btn_import, btn_guide, self.btn_update):
            actions.addWidget(button)
        actions.addStretch(1)
        self.body.addLayout(actions)
        btn_cashier.clicked.connect(lambda: self.navigate.emit("cashier"))
        btn_realtime.clicked.connect(lambda: self.navigate.emit("realtime"))
        btn_import.clicked.connect(lambda: self.navigate.emit("import"))
        btn_guide.clicked.connect(self._show_guide)
        self.btn_update.clicked.connect(self._check_update)

        # ---------- 下半区：墨黑数据 + 纸面备忘 ----------
        lower = QHBoxLayout()
        lower.setSpacing(12)
        ink = QWidget()
        ink.setObjectName("InkPanel")
        ink_layout = QVBoxLayout(ink)
        ink_layout.setContentsMargins(20, 16, 20, 16)
        ink_layout.setSpacing(4)
        ink_micro = QLabel("SYSTEM FLOW / 本地运行")
        ink_micro.setObjectName("InkText")
        ink_layout.addWidget(ink_micro)
        ink_title = QLabel("TODAY FLOW")
        ink_title.setObjectName("InkTitle")
        ink_layout.addWidget(ink_title)
        self.val_items_big = QLabel("0")
        self.val_items_big.setObjectName("DisplayNumber")
        self.val_items_big.setStyleSheet(
            'font-family: "DIN Condensed","Avenir Next Condensed";'
            "font-size: 44px; font-weight: 700; color: #F5F5F0;"
        )
        ink_layout.addWidget(self.val_items_big)
        self.val_items_label = QLabel("SALES ITEMS / 销售明细")
        self.val_items_label.setObjectName("InkText")
        ink_layout.addWidget(self.val_items_label)
        ink_layout.addStretch(1)
        self.val_tickets = self._ink_row(ink_layout, "TICKETS", "小票")
        self.val_span = self._ink_row(ink_layout, "SPAN", "数据跨度")
        self.val_db = self._ink_row(ink_layout, "DB", "数据库")
        ink_layout.addStretch(1)
        barcode = QLabel("▌▌▌ ▌ ▌▌ ▌▌▌   QIANSI / LOCAL SQLITE   ▌▌ ▌▌▌")
        barcode.setStyleSheet(
            "color: #5A5E63; font-family: Menlo, monospace; font-size: 7px;"
            "letter-spacing: 1px; background: transparent;"
        )
        ink_layout.addWidget(barcode)
        lower.addWidget(ink, 3)

        paper = QWidget()
        paper.setObjectName("PaperPanel")
        paper_layout = QVBoxLayout(paper)
        paper_layout.setContentsMargins(18, 16, 18, 14)
        paper_layout.setSpacing(7)
        notes_micro = QLabel("FIELD NOTES / 运营备忘")
        notes_micro.setObjectName("MicroLabel")
        paper_layout.addWidget(notes_micro)
        for num, title, body in [
            ("01", "先建档", "在实时库存录入商品，或在数据导入下载模板。"),
            ("02", "再收银", "扫码加入同一张小票，结账生成完整订单。"),
            ("03", "看补货", "库存与补货按打开当天给出建议。"),
        ]:
            row = QHBoxLayout()
            row.setSpacing(10)
            n = QLabel(num)
            n.setStyleSheet(
                "color: #14D0D0; font-family: Menlo, monospace; font-size: 9px;"
                "background: transparent;"
            )
            n.setFixedWidth(20)
            text_col = QVBoxLayout()
            text_col.setSpacing(0)
            t = QLabel(title)
            t.setStyleSheet(
                'color: #F2F2F2; font-family: "Songti SC","STSong","SimSun",serif;'
                "font-size: 15px; font-weight: 700; background: transparent;"
            )
            b = QLabel(body)
            b.setWordWrap(True)
            b.setStyleSheet("color: #A6A6A6; font-size: 10px; background: transparent;")
            text_col.addWidget(t)
            text_col.addWidget(b)
            row.addWidget(n, 0, Qt.AlignTop)
            row.addLayout(text_col, 1)
            paper_layout.addLayout(row)
            line = QFrame()
            line.setFrameShape(QFrame.HLine)
            line.setStyleSheet("color: #3C3C3C; background: #3C3C3C; max-height: 1px;")
            paper_layout.addWidget(line)
        paper_layout.addStretch(1)
        seal2 = QLabel("千")
        seal2.setAlignment(Qt.AlignCenter)
        seal2.setFixedSize(30, 30)
        seal2.setStyleSheet(
            "color: #B01F14; border: 2px solid #B01F14;"
            'font-family: "Songti SC","STSong","SimSun",serif; font-size: 16px;'
            "background: transparent;"
        )
        paper_layout.addWidget(seal2, 0, Qt.AlignRight)
        lower.addWidget(paper, 2)
        self.body.addLayout(lower, 1)

        self.lbl_tip = hint_label(
            f"当前版本 v{APP_VERSION}。入库、卖出、补货都会记录时间戳；"
            "库存不足会拒绝操作，不会产生半张订单。"
        )
        self.body.addWidget(self.lbl_tip)

        self._check_worker: FunctionWorker | None = None
        self._download_worker: DownloadWorker | None = None
        self._progress: QProgressDialog | None = None
        self.refresh()

    # ==========================================================
    def _data_cell(self, row: QHBoxLayout, en: str, cn: str, value: str):
        cell = QWidget()
        cell.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(cell)
        layout.setContentsMargins(14, 0, 14, 0)
        layout.setSpacing(0)
        micro = QLabel(en)
        micro.setObjectName("MicroLabel")
        number = QLabel(value)
        number.setObjectName("DisplayNumber")
        label = QLabel(cn)
        label.setStyleSheet("color: #A6A6A6; font-size: 10px; background: transparent;")
        layout.addWidget(micro)
        layout.addWidget(number)
        layout.addWidget(label)
        row.addWidget(cell, 1)
        if row.count() < 7:
            sep = QFrame()
            sep.setFrameShape(QFrame.VLine)
            sep.setStyleSheet("color: #3C3C3C; background: #3C3C3C; max-width: 1px;")
            row.addWidget(sep)
        return number

    def _ink_row(self, layout: QVBoxLayout, en: str, cn: str):
        row = QHBoxLayout()
        a = QLabel(en)
        a.setStyleSheet(
            "color: #8A8D88; font-family: Menlo, monospace; font-size: 8px;"
            "background: transparent;"
        )
        b = QLabel("—")
        b.setObjectName("InkNumber")
        c = QLabel(cn)
        c.setObjectName("InkText")
        row.addWidget(a)
        row.addStretch(1)
        row.addWidget(b)
        row.addSpacing(8)
        row.addWidget(c)
        layout.addLayout(row)
        return b

    # ==========================================================
    def refresh(self) -> None:
        try:
            stats = schema.db_stats()
            products = realtime.inventory_rows()
            stock_total = sum(float(row["stock_qty"]) for row in products)
            self.val_products.setText(f"{stats.get('products', 0):,}")
            self.val_stock.setText(f"{stock_total:,.0f}")
            self.val_orders.setText(f"{stats.get('transactions', 0):,}")
            self.val_events.setText(f"{stats.get('inventory_events', 0):,}")
            self.val_items_big.setText(f"{stats.get('transaction_items', 0):,}")
            self.val_tickets.setText(f"{stats.get('transactions', 0):,}")
            self.val_span.setText(f"{stats.get('span_days', 0)} D")
            self.val_db.setText(f"{stats.get('size_mb', 0):.1f} MB")
        except Exception:
            pass

    # ==========================================================
    # 检查更新
    # ==========================================================
    def _check_update(self) -> None:
        if self._check_worker is not None and self._check_worker.isRunning():
            return
        self.btn_update.setEnabled(False)
        self.btn_update.setText("检查中…")
        self.lbl_tip.setText("正在向 GitHub 查询最新版本…")

        self._check_worker = FunctionWorker(lambda: updater.check_for_update(APP_VERSION))
        self._check_worker.succeeded.connect(self._on_update_checked)
        self._check_worker.failed.connect(self._on_update_error)
        self._check_worker.start()

    def _restore_update_button(self) -> None:
        self.btn_update.setEnabled(True)
        self.btn_update.setText("检查更新")

    def _on_update_checked(self, info) -> None:
        self._restore_update_button()
        if not info.has_update:
            self.lbl_tip.setText(f"已是最新版本 v{APP_VERSION}")
            QMessageBox.information(self, "检查更新", f"当前已是最新版本 v{APP_VERSION}。")
            return

        notes = (info.notes or "").strip()
        if len(notes) > 500:
            notes = notes[:500] + "…"
        detail = f"当前版本：v{APP_VERSION}\n最新版本：{info.tag}\n\n{notes}"
        if not info.asset_name:
            answer = QMessageBox.question(
                self,
                "发现新版本",
                detail + "\n\n该版本没有当前平台的安装包，是否打开 Release 页面？",
            )
            if answer == QMessageBox.Yes:
                updater.open_release_page(info.html_url)
            return

        answer = QMessageBox.question(
            self,
            "发现新版本",
            detail + f"\n\n安装包：{info.asset_name}\n是否下载并打开安装包？",
        )
        if answer == QMessageBox.Yes:
            self._download_update(info)

    def _on_update_error(self, message: str) -> None:
        self._restore_update_button()
        self.lbl_tip.setText(f"检查更新失败：{message}")
        QMessageBox.warning(self, "检查更新失败", message)

    def _download_update(self, info) -> None:
        if self._download_worker is not None and self._download_worker.isRunning():
            return
        progress = QProgressDialog(
            f"正在下载 {info.asset_name}…", "取消", 0, 100, self
        )
        progress.setWindowTitle("下载更新")
        progress.setWindowModality(Qt.WindowModal)
        progress.setMinimumDuration(0)
        progress.setValue(0)
        progress.show()
        self._progress = progress

        worker = DownloadWorker(info, self)
        worker.progress.connect(self._on_download_progress)
        worker.succeeded.connect(self._on_download_done)
        worker.failed.connect(self._on_download_failed)
        progress.canceled.connect(worker.cancel)
        self._download_worker = worker
        worker.start()

    def _on_download_progress(self, done: int, total: int) -> None:
        if self._progress is None:
            return
        if total > 0:
            self._progress.setValue(min(100, int(done * 100 / total)))
            self._progress.setLabelText(
                f"正在下载… {done / 1024 / 1024:.1f} / {total / 1024 / 1024:.1f} MB"
            )
        else:
            self._progress.setLabelText(f"正在下载… {done / 1024 / 1024:.1f} MB")

    def _close_progress(self) -> None:
        if self._progress is not None:
            self._progress.close()
            self._progress = None

    def _on_download_done(self, path: str) -> None:
        self._close_progress()
        try:
            updater.launch_installer(path)
        except Exception as exc:
            QMessageBox.warning(
                self,
                "安装包已下载",
                f"安装包保存在：\n{path}\n\n自动打开失败：{exc}\n请手动打开该文件。",
            )
            return
        self.lbl_tip.setText(f"新版本已下载：{path}")
        QMessageBox.information(
            self,
            "更新已下载",
            "安装包已打开。\n\n"
            "Windows：按提示完成安装后，关闭当前窗口再启动新版本。\n"
            "macOS：把安装包里的 App 拖进 Applications 覆盖旧版本。\n\n"
            f"文件位置：\n{path}",
        )

    def _on_download_failed(self, message: str) -> None:
        self._close_progress()
        self.lbl_tip.setText(f"下载更新失败：{message}")
        if message != "已取消下载":
            QMessageBox.warning(self, "下载更新失败", message)

    def shutdown(self) -> None:
        stop_worker(self._check_worker)
        if self._download_worker is not None:
            self._download_worker.cancel()
            stop_worker(self._download_worker)

    def _show_guide(self) -> None:
        GuideDialog(self).exec()

    def on_show(self) -> None:
        self.refresh()
