"""只读本地界面资源及受限的 Qt 业务接口。"""

import json

from PySide6.QtCore import QObject, Qt, QUrl, Signal, Slot
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QMessageBox

from app.core import overview, realtime
from app.db import schema
from app.paths import resource_path
from app.ui.appearance import CITIES
from app.ui.worker import FunctionWorker
from app.version import APP_VERSION


class LocalPage(QWebEnginePage):
    def acceptNavigationRequest(self, url, kind, main):
        return main and url == QUrl.fromLocalFile(str(resource_path("assets", "terminal.html")))


class Bridge(QObject):
    result = Signal(str, str)

    def __init__(self, window):
        super().__init__(window)
        self.window = window
        self.workers = {}
        self.pending = False
        self.busy = False

    @Slot(result=str)
    def settings(self):
        return json.dumps(
            [
                self.window.mode.currentText(),
                self.window.city.currentText(),
                APP_VERSION,
                schema.get_config().get("motion", "auto"),
            ]
        )

    @Slot(str)
    def motion(self, mode):
        if mode in ("auto", "on", "off"):
            schema.set_config("motion", mode)

    @Slot(str, str)
    def theme(self, mode, city):
        if mode not in ("深色", "浅色", "自动") or city not in CITIES:
            return
        w = self.window
        if (mode, city) == (w.mode.currentText(), w.city.currentText()):
            return
        for box, value in ((w.mode, mode), (w.city, city)):
            box.blockSignals(True)
            box.setCurrentText(value)
            box.blockSignals(False)
        w.save_mode()

    @Slot(int)
    def tools(self, index):
        if index in (7, 13):
            self.window.settings_page.tabs.setCurrentIndex(int(index == 13))
            self.window.open_page(7)
        elif 1 <= index <= 6:
            self.window.open_page(index)
        elif 10 <= index <= 12:
            self.window.open_page(2)
            self.window.import_page._choose(("products", "receipt", "inventory")[index - 10])
        elif index == 8:
            self.window.home_page._show_guide()
        elif index == 9:
            self.window.home_page._check_update()

    @Slot(str)
    def refresh(self, key="overview"):
        if key not in ("overview", "rules"):
            return
        if key in self.workers:
            if key == "overview":
                self.pending = True
            return
        worker = FunctionWorker(overview.overview if key == "overview" else overview.associations, self)
        self.workers[key] = worker
        worker.succeeded.connect(self.loaded)
        worker.failed.connect(self.failed)
        worker.finished.connect(self.done)
        worker.start()

    @Slot(object)
    def loaded(self, value):
        self.result.emit("rules" if isinstance(value, list) else "overview", json.dumps(value, ensure_ascii=False))

    @Slot(str)
    def failed(self, message):
        self.result.emit("error", json.dumps(message))

    @Slot()
    def done(self):
        worker = self.sender()
        key = next(k for k, v in self.workers.items() if v is worker)
        del self.workers[key]
        worker.deleteLater()
        if key == "overview" and self.pending:
            self.pending = False
            self.refresh()

    @Slot(str, result=str)
    def scan(self, code):
        return realtime.resolve_code(code, source=realtime.SOURCE_BARCODE) or ""

    @Slot(str)
    def cashier(self, raw):
        if self.busy:
            return
        try:
            lines = self.validated_lines(raw)
            self.window.cashier_page.replace_ticket(lines)
            self.window.open_page(1)
        except (ValueError, TypeError) as exc:
            self.result.emit("error", json.dumps(str(exc)))

    @Slot(result=str)
    def ticket(self):
        return json.dumps(self.window.cashier_page.ticket_lines())

    @staticmethod
    def validated_lines(raw):
        products = {p["sku_id"]: p for p in realtime.inventory_rows()}
        lines = []
        for sku, qty, price in json.loads(raw):
            if sku not in products or type(qty) is not int or not 1 <= qty <= 99999:
                raise ValueError("商品或数量有误，请重新选购")
            if price != (products[sku]["price"] or 0):
                raise ValueError("价格已变化，请重新选购")
            lines.append(dict(sku_id=sku, sku_name=products[sku]["sku_name"] or sku, unit_price=price, qty=qty))
        return lines

    @Slot(str)
    def checkout(self, raw):
        if self.busy:
            return
        self.busy = True
        try:
            lines = self.validated_lines(raw)
            total = sum(x["unit_price"] * x["qty"] for x in lines)
            if (
                not lines
                or QMessageBox.question(
                    self.window,
                    "确认结账",
                    f"共 {sum(x['qty'] for x in lines)} 件，应收 ¥{total:.2f}。确认收款并扣减库存？",
                    QMessageBox.Yes | QMessageBox.No,
                    QMessageBox.No,
                )
                != QMessageBox.Yes
            ):
                self.result.emit("cancel", "null")
                return
            receipt = realtime.checkout_cart(lines)
            self.window.cashier_page.replace_ticket([])
            self.result.emit("paid", json.dumps(receipt["order_id"]))
            self.window._on_sale_completed(receipt["order_id"])
        except Exception as exc:
            self.result.emit("error", json.dumps(str(exc)))
        finally:
            self.busy = False


def terminal(window):
    view = QWebEngineView(window)
    view.setContextMenuPolicy(Qt.NoContextMenu)
    view.setAcceptDrops(False)
    page = LocalPage(view)
    view.setPage(page)
    page.settings().setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls, False)
    page.settings().setAttribute(QWebEngineSettings.JavascriptCanOpenWindows, False)
    channel = QWebChannel(page)
    window.bridge = Bridge(window)
    channel.registerObject("desktop", window.bridge)
    page.setWebChannel(channel)
    view.load(QUrl.fromLocalFile(str(resource_path("assets", "terminal.html"))))
    return view
