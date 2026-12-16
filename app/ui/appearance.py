"""本地日照估算与启动页。"""

import math
import re
from datetime import datetime, timedelta, timezone

from PySide6.QtWidgets import QApplication, QWidget

from app.ui.theme import COLORS, QSS

CITIES = {
    "上海": (31.23, 121.47),
    "北京": (39.9, 116.41),
    "广州": (23.13, 113.26),
    "深圳": (22.54, 114.06),
    "杭州": (30.27, 120.15),
    "南京": (32.06, 118.8),
    "武汉": (30.59, 114.3),
    "成都": (30.57, 104.07),
    "重庆": (29.56, 106.55),
    "西安": (34.34, 108.94),
    "哈尔滨": (45.8, 126.53),
    "乌鲁木齐": (43.82, 87.62),
}
DARK = COLORS.copy()
LIGHT = dict(
    zip(
        [
            "191919",
            "1F1F22",
            "26262A",
            "F2F2F2",
            "A6A6A6",
            "3C3C3C",
            "35373C",
            "14D0D0",
            "0FA8A8",
            "123A3C",
            "FFB700",
            "3A2F16",
            "FF5F4D",
            "3A2320",
            "7D8FFF",
            "232A52",
            "F5F5F0",
            "101110",
            "131416",
            "17181B",
            "1C1C1F",
            "242428",
            "2A2A2D",
            "B3B3B3",
            "E5E5E5",
            "CFCFCF",
            "2C2C2F",
            "7EE7E7",
            "6FE3B4",
            "FFD08A",
            "FF8A80",
            "8FB4F0",
            "12352E",
            "1E2A3C",
            "2A2D31",
        ],
        [
            "EAEAE4",
            "F8F8F4",
            "E2E4DE",
            "181B1A",
            "535855",
            "C1C4BD",
            "C9CBC6",
            "006B6A",
            "00605F",
            "CBEAE6",
            "975200",
            "FDEACC",
            "B03324",
            "FFE0DC",
            "354988",
            "DDE4FF",
            "1A1B1C",
            "FFFFFF",
            "FCFCF7",
            "F6F6F1",
            "EFEFEA",
            "E5E5DE",
            "DBDDD8",
            "545754",
            "343735",
            "474A48",
            "EDEDE7",
            "006666",
            "005944",
            "804300",
            "97271E",
            "234D81",
            "D7F2E8",
            "DCE8FA",
            "CBD0CB",
        ],
        strict=True,
    )
)


def daylight(city, now=None):
    now = now or datetime.now(timezone(timedelta(hours=8)))
    lat, lon = CITIES[city]
    t = math.tau * (now.timetuple().tm_yday - 1) / 365
    c, s = math.cos, math.sin
    eq = 229.18 * (0.000075 + 0.001868 * c(t) - 0.032077 * s(t) - 0.014615 * c(2 * t) - 0.040849 * s(2 * t))
    dec = (
        0.006918
        - 0.399912 * c(t)
        + 0.070257 * s(t)
        - 0.006758 * c(2 * t)
        + 0.000907 * s(2 * t)
        - 0.002697 * c(3 * t)
        + 0.00148 * s(3 * t)
    )
    lat = math.radians(lat)
    half = 4 * math.degrees(math.acos((c(math.radians(90.833)) - s(lat) * s(dec)) / (c(lat) * c(dec))))
    return abs(now.hour * 60 + now.minute - (1200 - 4 * lon - eq)) < half


def paper(css):
    return re.sub(r"#([a-fA-F0-9]{6})", lambda m: "#" + LIGHT.get(m[1].upper(), m[1]), css)


def apply_mode(window, light):
    COLORS.update({k: paper(v) if light else v for k, v in DARK.items()})
    QApplication.instance().setStyleSheet(paper(QSS) if light else QSS)
    for w in window.findChildren(QWidget):
        current = w.styleSheet()
        if not current:
            continue
        if current != w.property("appliedCss"):
            w.setProperty("baseCss", current)
        css = w.property("baseCss")
        value = paper(css) if light else css
        w.setProperty("appliedCss", value)
        w.setStyleSheet(value)
    window.update()
