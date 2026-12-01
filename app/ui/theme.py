"""千斯仓储 · 纸墨 / 信号青 / 全直角主题。

视觉参考终末地官网的工业编辑风：奶油纸底、墨黑字、信号青、全直角、
宋体标题、等宽数字。信号青只用于需要被看见的地方。
"""

from __future__ import annotations

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication

COLORS = {
    "bg": "#E8E8E2",
    "card": "#F2F2EC",
    "card_soft": "#DCDDD6",
    "ink": "#101110",
    "muted": "#4A4C48",
    "border": "#C9CBC5",
    "border_dark": "#B6B8B3",
    "green": "#006A6A",
    "green_dark": "#005252",
    "green_soft": "#D9ECEA",
    "cyan": "#14D0D0",
    "amber": "#D9822B",
    "amber_soft": "#F2E4D2",
    "red": "#B01F14",
    "red_soft": "#F4DAD5",
    "blue": "#1B3FB0",
    "blue_soft": "#DDE3F5",
    "cream": "#F5F5F0",
}

QSS = """
QWidget {
    color: #101110;
    font-size: 13px;
    font-family: "PingFang SC", "Microsoft YaHei UI", "Microsoft YaHei",
                 "Noto Sans CJK SC", "Source Han Sans SC";
}

QMainWindow, QDialog { background: #E8E8E2; }

QStatusBar {
    background: #F2F2EC;
    border-top: 1px solid #101110;
    color: #4A4C48;
    font-size: 11px;
}
QStatusBar::item { border: none; }

QPushButton {
    background: #101110;
    color: #F5F5F0;
    border: 1px solid #101110;
    border-left: 4px solid #14D0D0;
    border-radius: 0;
    padding: 7px 16px;
    min-height: 20px;
    font-size: 12px;
    font-weight: 600;
}
QPushButton:hover { background: #006A6A; border-color: #006A6A; }
QPushButton:pressed { background: #005252; }
QPushButton:disabled { background: #DCDDD6; color: #8A8D88; border-color: #C9CBC5; }

QPushButton[variant="ghost"] {
    background: #F2F2EC;
    color: #101110;
    border: 1px solid #B6B8B3;
    border-left: 1px solid #B6B8B3;
    font-weight: 500;
}
QPushButton[variant="ghost"]:hover { background: #D9ECEA; border-color: #006A6A; color: #006A6A; }
QPushButton[variant="ghost"]:disabled { color: #9B9E99; border-color: #D2D4CE; background: #EDEDE7; }

QPushButton[variant="danger"] {
    background: #F2F2EC;
    color: #B01F14;
    border: 1px solid #B01F14;
    border-left: 1px solid #B01F14;
    font-weight: 500;
}
QPushButton[variant="danger"]:hover { background: #F4DAD5; }

QPushButton#CheckoutButton {
    background: #14D0D0;
    color: #101110;
    border: 1px solid #101110;
    border-left: 4px solid #101110;
    font-family: "DIN Condensed", "Avenir Next Condensed", "Arial Narrow";
    font-size: 20px;
    font-weight: 700;
    padding: 10px 18px;
}
QPushButton#CheckoutButton:hover { background: #10B8B8; }

QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    background: #F2F2EC;
    border: 1px solid #B6B8B3;
    border-radius: 0;
    padding: 5px 8px;
    min-height: 22px;
    selection-background-color: #14D0D0;
    selection-color: #101110;
}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
    border: 1px solid #006A6A;
    background: #F8F8F2;
}
QSpinBox::up-button, QSpinBox::down-button,
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
    width: 16px; border: none; background: transparent;
}
QComboBox::drop-down { border: none; width: 22px; }
QComboBox QAbstractItemView {
    background: #F2F2EC;
    border: 1px solid #101110;
    selection-background-color: #14D0D0;
    selection-color: #101110;
    outline: none;
}

QTableWidget {
    background: #F2F2EC;
    border: 1px solid #101110;
    border-radius: 0;
    gridline-color: #D2D4CE;
    alternate-background-color: #EDEDE7;
    selection-background-color: #D9ECEA;
    selection-color: #101110;
    outline: none;
}
QTableWidget::item { padding: 5px 7px; }
QHeaderView::section {
    background: #101110;
    color: #F5F5F0;
    border: none;
    border-bottom: 2px solid #14D0D0;
    border-right: 1px solid #333733;
    padding: 8px 7px;
    font-size: 11px;
    font-family: "Menlo", "Courier New";
    font-weight: 600;
}
QTableCornerButton::section { background: #DCDDD6; border: none; }

QTableWidget#TicketTable {
    background: #101110;
    color: #F5F5F0;
    alternate-background-color: #1A1D1A;
    border: 1px solid #101110;
    gridline-color: #333733;
    selection-background-color: #14D0D0;
    selection-color: #101110;
}
QTableWidget#TicketTable::item { color: #F5F5F0; padding: 5px 7px; }
QTableWidget#TicketTable QHeaderView::section {
    background: #101110;
    color: #14D0D0;
    border-bottom: 1px solid #4A4E4A;
    border-right: 1px solid #333733;
}
QTableWidget#TicketTable QTableCornerButton::section { background: #101110; }

QTabWidget::pane {
    border: 1px solid #101110;
    border-radius: 0;
    background: #F2F2EC;
    top: -1px;
}
QTabBar::tab {
    background: transparent;
    color: #4A4C48;
    padding: 8px 16px;
    margin-right: 2px;
    border-bottom: 2px solid transparent;
    font-size: 12px;
}
QTabBar::tab:hover { color: #006A6A; }
QTabBar::tab:selected {
    color: #101110;
    border-bottom: 2px solid #14D0D0;
    font-weight: 600;
}

QTextEdit, QPlainTextEdit {
    background: #F2F2EC;
    border: 1px solid #B6B8B3;
    border-radius: 0;
    padding: 12px;
    font-size: 13px;
    selection-background-color: #14D0D0;
    selection-color: #101110;
}

QLabel#PageTitle {
    font-family: "Songti SC", "STSong", "SimSun", "Noto Serif CJK SC", serif;
    font-size: 38px;
    font-weight: 700;
    color: #101110;
}
QLabel#MicroLabel {
    color: #4A4C48;
    font-family: "Menlo", "Courier New";
    font-size: 8px;
    letter-spacing: 1px;
}
QLabel#DisplayTitle {
    font-family: "Songti SC", "STSong", "SimSun", "Noto Serif CJK SC", serif;
    font-size: 34px;
    font-weight: 700;
    color: #101110;
}
QLabel#DisplayNumber {
    font-family: "DIN Condensed", "Avenir Next Condensed", "Arial Narrow";
    font-size: 38px;
    font-weight: 700;
    color: #101110;
}
QLabel#InkTitle {
    font-family: "DIN Condensed", "Avenir Next Condensed", "Arial Narrow";
    font-size: 20px;
    font-weight: 700;
    color: #F5F5F0;
    letter-spacing: 1px;
}
QLabel#InkText { color: #B8BDB8; font-size: 11px; }
QLabel#InkNumber {
    font-family: "DIN Condensed", "Avenir Next Condensed", "Arial Narrow";
    font-size: 30px;
    font-weight: 700;
    color: #F5F5F0;
}
QWidget#InkPanel { background: #101110; border: 1px solid #101110; }
QWidget#PaperPanel { background: #F2F2EC; border: 1px solid #101110; }
QLabel#PageHint { font-size: 12px; color: #4A4C48; }
QLabel#SectionTitle {
    font-family: "Songti SC", "STSong", "SimSun", "Noto Serif CJK SC", serif;
    font-size: 16px;
    font-weight: 700;
    color: #101110;
}
QLabel#Muted { color: #4A4C48; font-size: 11px; }

QLabel#PillGreen {
    background: #D9ECEA; color: #006A6A; border: 1px solid #006A6A;
    border-radius: 0; padding: 3px 9px; font-size: 11px;
}
QLabel#PillAmber {
    background: #F2E4D2; color: #8A4B10; border: 1px solid #D9822B;
    border-radius: 0; padding: 3px 9px; font-size: 11px;
}
QLabel#PillRed {
    background: #F4DAD5; color: #B01F14; border: 1px solid #B01F14;
    border-radius: 0; padding: 3px 9px; font-size: 11px;
}
QLabel#Banner {
    background: #F2E4D2; color: #6B3F0A; border: 1px solid #D9822B;
    border-radius: 0; padding: 9px 12px; font-size: 12px;
}

QListWidget { background: transparent; border: none; outline: none; }
QListWidget::item {
    height: 54px;
    padding-left: 18px;
    border-radius: 0;
    margin: 0;
    color: #4A4C48;
    font-size: 12px;
}
QListWidget::item:hover { background: #DCDDD6; }
QListWidget::item:selected {
    background: #14D0D0;
    color: #101110;
    font-weight: 600;
    border-left: 3px solid #101110;
}

QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: #B6B8B3; border-radius: 0; min-height: 28px; }
QScrollBar::handle:vertical:hover { background: #006A6A; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal { background: transparent; height: 10px; margin: 2px; }
QScrollBar::handle:horizontal { background: #B6B8B3; border-radius: 0; min-width: 28px; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }

QCheckBox { spacing: 7px; color: #101110; font-size: 12px; }
QCheckBox::indicator {
    width: 14px; height: 14px; border: 1px solid #101110;
    background: #F2F2EC; border-radius: 0;
}
QCheckBox::indicator:checked { background: #14D0D0; }

QSplitter::handle { background: #C9CBC5; }
QSplitter::handle:horizontal { width: 1px; }
QSplitter::handle:vertical { height: 1px; }

QToolTip {
    background: #101110; color: #F5F5F0; border: none;
    padding: 6px 8px; border-radius: 0;
}
"""


def apply_theme(app: QApplication) -> None:
    """设置全局字体、Fusion 风格与 QSS。"""
    app.setStyle("Fusion")

    font = QFont()
    font.setFamilies(
        [
            "PingFang SC",
            "Microsoft YaHei UI",
            "Microsoft YaHei",
            "Noto Sans CJK SC",
            "Source Han Sans SC",
            "Segoe UI",
        ]
    )
    font.setPointSize(10)
    app.setFont(font)
    app.setStyleSheet(QSS)
