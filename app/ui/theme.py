"""千斯仓储 · 深色纸墨 / 信号青主题。

参考终末地官网 v4 的暗色底、灰阶分层与单一信号色。
深色下不再用纯黑，而是暖炭黑 + 灰阶层 + 信号青点缀。
"""

from __future__ import annotations

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication

COLORS = {
    "bg": "#191919",
    "card": "#1F1F22",
    "card_soft": "#26262A",
    "ink": "#F2F2F2",
    "muted": "#A6A6A6",
    "border": "#3C3C3C",
    "border_dark": "#35373C",
    "green": "#14D0D0",
    "green_dark": "#0FA8A8",
    "green_soft": "#123A3C",
    "cyan": "#14D0D0",
    "amber": "#FFB700",
    "amber_soft": "#3A2F16",
    "red": "#FF5F4D",
    "red_soft": "#3A2320",
    "blue": "#7D8FFF",
    "blue_soft": "#232A52",
    "cream": "#F5F5F0",
}

QSS = """
QWidget {
    color: #F2F2F2;
    font-size: 13px;
    font-family: "PingFang SC", "Microsoft YaHei UI", "Microsoft YaHei",
                 "Noto Sans CJK SC", "Source Han Sans SC";
}

QMainWindow, QDialog { background: #191919; }

QStatusBar {
    background: #1F1F22;
    border-top: 1px solid #3C3C3C;
    color: #A6A6A6;
    font-size: 11px;
}
QStatusBar::item { border: none; }

QPushButton {
    background: #F2F2F2;
    color: #101110;
    border: 1px solid #F2F2F2;
    border-radius: 0;
    padding: 7px 16px;
    min-height: 20px;
    font-size: 12px;
    font-weight: 600;
}
QPushButton:hover { background: #E5E5E5; }
QPushButton:pressed { background: #CFCFCF; }
QPushButton:disabled { background: #2A2A2D; color: #6E6E72; border-color: #2A2A2D; }

QPushButton[variant="ghost"] {
    background: transparent;
    color: #F2F2F2;
    border: 1px solid #B3B3B3;
    font-weight: 500;
}
QPushButton[variant="ghost"]:hover { background: #123A3C; border-color: #14D0D0; color: #14D0D0; }
QPushButton[variant="ghost"]:disabled { color: #6E6E72; border-color: #3C3C3C; background: transparent; }

QPushButton[variant="danger"] {
    background: transparent;
    color: #FF5F4D;
    border: 1px solid #FF5F4D;
    font-weight: 500;
}
QPushButton[variant="danger"]:hover { background: #3A2320; }

QPushButton#CheckoutButton {
    background: #14D0D0;
    color: #101110;
    border: 1px solid #14D0D0;
    font-family: "DIN Condensed", "Avenir Next Condensed", "Arial Narrow";
    font-size: 20px;
    font-weight: 700;
    padding: 10px 18px;
}
QPushButton#CheckoutButton:hover { background: #10B8B8; }

QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    background: #1F1F22;
    border: 1px solid #35373C;
    border-radius: 0;
    padding: 5px 8px;
    min-height: 22px;
    color: #F2F2F2;
    selection-background-color: #14D0D0;
    selection-color: #101110;
}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
    border: 1px solid #14D0D0;
    background: #242428;
}
QSpinBox::up-button, QSpinBox::down-button,
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
    width: 16px; border: none; background: transparent;
}
QComboBox::drop-down { border: none; width: 22px; }
QComboBox QAbstractItemView {
    background: #1F1F22;
    border: 1px solid #3C3C3C;
    color: #F2F2F2;
    selection-background-color: #14D0D0;
    selection-color: #101110;
    outline: none;
}

QTableWidget {
    background: #1F1F22;
    color: #F2F2F2;
    border: 1px solid #3C3C3C;
    border-radius: 0;
    gridline-color: #2C2C2F;
    alternate-background-color: #1C1C1F;
    selection-background-color: #123A3C;
    selection-color: #F2F2F2;
    outline: none;
}
QTableWidget::item { padding: 5px 7px; }
QHeaderView::section {
    background: #26262A;
    color: #F2F2F2;
    border: none;
    border-bottom: 2px solid #14D0D0;
    border-right: 1px solid #3C3C3C;
    padding: 8px 7px;
    font-size: 11px;
    font-family: "Menlo", "Courier New";
    font-weight: 600;
}
QTableCornerButton::section { background: #26262A; border: none; }

QTableWidget#TicketTable {
    background: #131416;
    color: #F5F5F0;
    border: 1px solid #2C2C2F;
    gridline-color: #26262A;
    alternate-background-color: #17181B;
    selection-background-color: #14D0D0;
    selection-color: #101110;
}
QTableWidget#TicketTable::item { color: #F5F5F0; padding: 5px 7px; }
QTableWidget#TicketTable QHeaderView::section {
    background: #131416;
    color: #14D0D0;
    border-bottom: 1px solid #3C3C3C;
    border-right: 1px solid #2C2C2F;
}
QTableWidget#TicketTable QTableCornerButton::section { background: #131416; }

QTabWidget::pane {
    border: 1px solid #3C3C3C;
    border-radius: 0;
    background: #1F1F22;
    top: -1px;
}
QTabBar::tab {
    background: transparent;
    color: #A6A6A6;
    padding: 8px 16px;
    margin-right: 2px;
    border-bottom: 2px solid transparent;
    font-size: 12px;
}
QTabBar::tab:hover { color: #14D0D0; }
QTabBar::tab:selected {
    color: #F2F2F2;
    border-bottom: 2px solid #14D0D0;
    font-weight: 600;
}

QTextEdit, QPlainTextEdit {
    background: #1F1F22;
    border: 1px solid #35373C;
    border-radius: 0;
    padding: 12px;
    font-size: 13px;
    color: #F2F2F2;
    selection-background-color: #14D0D0;
    selection-color: #101110;
}

QLabel#PageTitle {
    font-family: "Songti SC", "STSong", "SimSun", "Noto Serif CJK SC", serif;
    font-size: 38px;
    font-weight: 700;
    color: #F2F2F2;
}
QLabel#MicroLabel {
    color: #A6A6A6;
    font-family: "Menlo", "Courier New";
    font-size: 8px;
    letter-spacing: 1px;
}
QLabel#DisplayTitle {
    font-family: "Songti SC", "STSong", "SimSun", "Noto Serif CJK SC", serif;
    font-size: 34px;
    font-weight: 700;
    color: #F2F2F2;
}
QLabel#DisplayNumber {
    font-family: "DIN Condensed", "Avenir Next Condensed", "Arial Narrow";
    font-size: 38px;
    font-weight: 700;
    color: #F2F2F2;
}
QLabel#InkTitle {
    font-family: "DIN Condensed", "Avenir Next Condensed", "Arial Narrow";
    font-size: 20px;
    font-weight: 700;
    color: #F5F5F0;
    letter-spacing: 1px;
}
QLabel#InkText { color: #A6A6A6; font-size: 11px; }
QLabel#InkNumber {
    font-family: "DIN Condensed", "Avenir Next Condensed", "Arial Narrow";
    font-size: 30px;
    font-weight: 700;
    color: #F5F5F0;
}
QWidget#InkPanel { background: #131416; border: 1px solid #2C2C2F; }
QWidget#PaperPanel { background: #1F1F22; border: 1px solid #3C3C3C; }
QLabel#Muted { color: #A6A6A6; font-size: 11px; }
QLabel#PageHint { font-size: 12px; color: #A6A6A6; }
QLabel#SectionTitle {
    font-family: "Songti SC", "STSong", "SimSun", "Noto Serif CJK SC", serif;
    font-size: 16px;
    font-weight: 700;
    color: #F2F2F2;
}

QLabel#PillGreen {
    background: #123A3C; color: #7EE7E7; border: 1px solid #14D0D0;
    border-radius: 0; padding: 3px 9px; font-size: 11px;
}
QLabel#PillAmber {
    background: #3A2F16; color: #FFD08A; border: 1px solid #FFB700;
    border-radius: 0; padding: 3px 9px; font-size: 11px;
}
QLabel#PillRed {
    background: #3A2320; color: #FF8A80; border: 1px solid #FF5F4D;
    border-radius: 0; padding: 3px 9px; font-size: 11px;
}
QLabel#Banner {
    background: #3A2F16; color: #FFD08A; border: 1px solid #FFB700;
    border-radius: 0; padding: 9px 12px; font-size: 12px;
}

QListWidget { background: transparent; border: none; outline: none; }
QListWidget::item {
    height: 54px;
    padding-left: 18px;
    border-radius: 0;
    margin: 0;
    color: #A6A6A6;
    font-size: 12px;
}
QListWidget::item:hover { background: #26262A; }
QListWidget::item:selected {
    background: #26262A;
    color: #F2F2F2;
    font-weight: 600;
    border-left: 3px solid #14D0D0;
}

QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: #4A4D49; border-radius: 0; min-height: 28px; }
QScrollBar::handle:vertical:hover { background: #14D0D0; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal { background: transparent; height: 10px; margin: 2px; }
QScrollBar::handle:horizontal { background: #4A4D49; border-radius: 0; min-width: 28px; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }

QCheckBox { spacing: 7px; color: #F2F2F2; font-size: 12px; }
QCheckBox::indicator {
    width: 14px; height: 14px; border: 1px solid #B3B3B3;
    background: #1F1F22; border-radius: 0;
}
QCheckBox::indicator:checked { background: #14D0D0; }

QSplitter::handle { background: #3C3C3C; }
QSplitter::handle:horizontal { width: 1px; }
QSplitter::handle:vertical { height: 1px; }

QToolTip {
    background: #101110; color: #F5F5F0; border: none;
    padding: 6px 8px; border-radius: 0;
}
"""


def apply_theme(app: QApplication) -> None:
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
