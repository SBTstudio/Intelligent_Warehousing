"""生成「千斯青 / 终末地工业编辑风」mockup。

参考设计语言：奶油纸底、墨黑文字、全直角、信号色只做点缀；
加入千斯的雾、山、竹、印章与宋体标题。
"""

from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
S = 2
W, H = 1320 * S, 840 * S

PAPER = "#E8E8E2"
PANEL = "#F2F2EC"
PANEL_DARK = "#DCDDD6"
INK = "#101110"
INK2 = "#4A4C48"
LINE = "#B6B8B3"
LINE_SOFT = "#D2D4CE"
CYAN = "#14D0D0"
CYAN_TEXT = "#006A6A"
CYAN_DARK = "#10B8B8"
CREAM = "#F5F5F0"
RED = "#B01F14"
GREEN = "#2F9E44"
MIST = "#D7DED7"
BAMBOO = "#A9B4A9"

FONT_CN = "/System/Library/Fonts/Hiragino Sans GB.ttc"
FONT_SONG = "/System/Library/Fonts/Supplemental/Songti.ttc"
FONT_DIN = "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"
FONT_AVENIR = "/System/Library/Fonts/Avenir Next Condensed.ttc"
FONT_MONO = "/System/Library/Fonts/SFNSMono.ttf"


def sc(v: float) -> int:
    return int(round(v * S))


def f_cn(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_CN, sc(size), index=2 if bold else 0)


def f_song(size: int, light: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_SONG, sc(size), index=3 if light else 0)


def f_din(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_DIN, sc(size))


def f_avenir(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_AVENIR, sc(size), index=0)


def f_mono(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_MONO, sc(size))


def text(draw, x, y, value, font, fill=INK, anchor="la", spacing=0):
    if not spacing:
        draw.text((sc(x), sc(y)), value, font=font, fill=fill, anchor=anchor)
        return
    cursor = x
    for ch in value:
        draw.text((sc(cursor), sc(y)), ch, font=font, fill=fill, anchor=anchor)
        cursor += draw.textlength(ch, font=font) / S + spacing


def line(draw, xy, fill=LINE, width=1):
    draw.line([(sc(x), sc(y)) for x, y in xy], fill=fill, width=max(1, sc(width)))


def rect(draw, box, fill=None, outline=LINE, width=1):
    draw.rectangle(
        [sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])],
        fill=fill,
        outline=outline,
        width=max(1, sc(width)),
    )


def vtext(draw, x, y, value, font, fill=INK, step=None):
    step = step or (font.size / S * 0.98)
    for i, ch in enumerate(value):
        draw.text((sc(x), sc(y + i * step)), ch, font=font, fill=fill, anchor="la")


def seal(draw, x, y, size=46, value="千"):
    rect(draw, (x, y, x + size, y + size), None, RED, 2)
    if len(value) == 1:
        text(draw, x + size / 2, y + size * 0.48, value, f_song(size * 0.55), RED, anchor="mm")
    else:
        text(draw, x + size * 0.30, y + size * 0.48, value[0], f_song(size * 0.33), RED, anchor="mm")
        text(draw, x + size * 0.70, y + size * 0.48, value[1], f_song(size * 0.33), RED, anchor="mm")


def paper_texture(img: Image.Image) -> Image.Image:
    # 轻微纸纹，保持“纸”的质感但不抢内容
    rng = random.Random(1120)
    small = Image.new("L", (330, 210), 128)
    px = small.load()
    for yy in range(210):
        for xx in range(330):
            px[xx, yy] = 128 + rng.randint(-5, 5)
    noise = small.resize(img.size, Image.Resampling.BILINEAR).convert("RGB")
    return Image.blend(img, noise, 0.025)


def wash_and_bamboo(draw):
    """很轻的千斯山水 / 等高线 / 竹影，只作为背景，不压文字。"""
    # 远山：低对比、灰绿
    for i, (top, color) in enumerate([(430, "#DDE3DC"), (490, "#D5DDD5"), (560, "#CCD4CB")]):
        points = [(1200, 840), (1320, 840), (1320, top), (1240, top + 40), (1160, top + 10)]
        draw.polygon([(sc(x), sc(y)) for x, y in points], fill=color)
    # 等高线
    for k in range(18):
        base = 80 + k * 18
        pts = []
        for i in range(0, 161):
            x = 780 + i * 3
            y = base + 26 * math.sin((x + k * 27) / 78) + 10 * math.sin(x / 23 + k)
            pts.append((x, y))
        line(draw, pts, "#C9D1C9", 1)
    # 竹竿
    rng = random.Random(42)
    for i in range(9):
        x = 1160 + i * 18 + rng.randint(-4, 4)
        line(draw, [(x, 110), (x + rng.randint(-14, 14), 840)], BAMBOO, 2)
        for j in range(5):
            y = 190 + j * 110 + rng.randint(-20, 20)
            side = -1 if j % 2 else 1
            line(draw, [(x, y), (x + side * 34, y - 16)], BAMBOO, 1)
            line(draw, [(x, y), (x + side * 24, y + 10)], BAMBOO, 1)


def grid(draw):
    # 极细的工程纸网格
    for x in range(0, 1320, 30):
        line(draw, [(x, 0), (x, 840)], "#DEE0DA", 1)
    for y in range(0, 840, 30):
        line(draw, [(0, y), (1320, y)], "#DEE0DA", 1)


def sidebar(draw, active: int):
    # 黑色书脊 + 纸面导航
    rect(draw, (0, 0, 54, 840), INK, INK, 0)
    vtext(draw, 17, 80, "千斯", f_song(24, light=False), CREAM, 26)
    vtext(draw, 18, 188, "仓储终端", f_cn(9), "#9A9D99", 14)
    line(draw, [(54, 0), (54, 840)], INK, 2)
    rect(draw, (54, 0, 210, 840), PAPER, PAPER, 0)

    text(draw, 72, 24, "QIANSI", f_din(22), INK, spacing=1.0)
    text(draw, 73, 48, "仓储管理终端", f_cn(9), INK2)
    line(draw, [(72, 72), (190, 72)], INK, 1)

    items = [
        ("01", "首页", "COMMAND"),
        ("02", "收银台", "CASHIER"),
        ("03", "数据导入", "INGEST"),
        ("04", "实时库存", "INVENTORY"),
        ("05", "购物篮分析", "BASKET"),
        ("06", "库存与补货", "SUPPLY"),
        ("07", "分析报告", "REPORT"),
        ("08", "参数配置", "CONFIG"),
    ]
    y = 98
    for i, (num, cn, en) in enumerate(items):
        is_active = i == active
        if is_active:
            rect(draw, (64, y - 9, 198, y + 36), CYAN, CYAN, 0)
        text(draw, 72, y, num, f_mono(8), INK if is_active else "#777A74")
        text(draw, 96, y - 8, cn, f_cn(13, True), INK if is_active else "#5E605B")
        text(draw, 96, y + 12, en, f_mono(6), INK if is_active else "#8D908A", spacing=0.6)
        y += 59

    line(draw, [(72, 660), (190, 660)], INK, 1)
    rect(draw, (72, 680, 80, 688), CYAN, CYAN, 0)
    text(draw, 88, 678, "SIGNAL ONLINE", f_mono(7), CYAN_TEXT, spacing=0.7)
    text(draw, 72, 708, "QIANSI / 01", f_mono(7), "#777A74", spacing=0.7)
    text(draw, 72, 728, "v1.0.6", f_mono(7), "#777A74")


def topbar(draw, section: str, section_cn: str, index: str, right: str):
    label = f"{index} / {section}"
    text(draw, 250, 24, label, f_mono(8), INK2, spacing=0.9)
    latin_w = draw.textlength(label, font=f_mono(8)) / S + max(0, len(label) - 1) * 0.9
    text(draw, 250 + latin_w + 10, 24, section_cn, f_cn(8), CYAN_TEXT)
    text(draw, 1050, 24, right, f_mono(7), "#6C706A", spacing=0.7)
    text(draw, 1166, 24, "SIGNAL / 03", f_mono(7), CYAN_TEXT, spacing=0.7)
    line(draw, [(250, 50), (1260, 50)], INK, 1)


def home():
    base = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(base)
    grid(d)
    wash_and_bamboo(d)
    sidebar(d, 0)
    topbar(d, "QIANSI OPERATIONS", "千斯运营", "01", "2026.12.01   /   晴 12°C")

    # 标题：宋体大字 + 英文小字 + 千斯印章
    text(d, 250, 78, "现代仓储 · 山城终端", f_cn(9), CYAN_TEXT, spacing=0.7)
    text(d, 244, 96, "千斯仓储", f_song(64, light=False), INK)
    text(d, 250, 181, "QIANSI WAREHOUSE TERMINAL", f_din(15), INK2, spacing=1.5)
    line(d, [(250, 205), (470, 205)], CYAN, 3)
    text(d, 250, 216, "让每一笔进出，都落在该落的位置。", f_song(14, light=True), INK2)
    seal(d, 1160, 92, 52, "千斯")

    # 背景大字
    text(d, 1000, 140, "QIANSI", f_din(78), "#D5D9D2", spacing=2.0)
    vtext(d, 1224, 170, "千斯", f_song(24, light=True), "#A8B1A8", 25)

    # 数据条：不要卡片，做编辑式数字栏
    stats = [
        ("01 / PRODUCTS", "商品", "102", "ACTIVE SKU"),
        ("02 / STOCK", "库存", "7,842", "ON HAND"),
        ("03 / ORDERS", "订单", "27,450", "183 DAYS"),
        ("04 / SIGNAL", "变动", "0", "TODAY"),
    ]
    x = 250
    line(d, [(250, 300), (1260, 300)], INK, 1)
    line(d, [(250, 405), (1260, 405)], INK, 1)
    for i, (en, cn, value, sub) in enumerate(stats):
        text(d, x, 318, en, f_mono(7), INK2, spacing=0.7)
        text(d, x, 338, value, f_din(40), INK)
        text(d, x, 385, f"{cn} / {sub}", f_cn(8), INK2)
        if i:
            line(d, [(x - 12, 312), (x - 12, 394)], LINE, 1)
        x += 260

    # 按钮：全直角，用信号青做唯一填充
    y = 438
    rect(d, (250, y, 470, y + 46), INK, INK, 0)
    rect(d, (250, y, 258, y + 46), CYAN, CYAN, 0)
    text(d, 274, y + 9, "OPEN CASHIER", f_din(16), CREAM, spacing=1.0)
    text(d, 274, y + 29, "打开收银台", f_cn(8), "#B8BDB8")
    for i, (en, cn) in enumerate([("INVENTORY", "实时库存"), ("INGEST", "数据导入"), ("GUIDE", "使用指南")]):
        bx = 488 + i * 150
        rect(d, (bx, y, bx + 138, y + 46), PANEL, INK, 1)
        text(d, bx + 12, y + 9, en, f_din(12), INK, spacing=0.7)
        text(d, bx + 12, y + 28, cn, f_cn(8), INK2)
    text(d, 1110, y + 9, "CHECK UPDATE", f_mono(7), INK2, spacing=0.7)
    text(d, 1110, y + 25, "v1.0.6 → latest", f_mono(7), CYAN_TEXT)

    # 今日流水：纸面 + 墨线 + 青色折线
    rect(d, (250, 520, 850, 772), PANEL, INK, 1)
    text(d, 268, 536, "DAILY FLOW", f_mono(8), INK2, spacing=0.8)
    text(d, 342, 536, "今日流水", f_cn(8), INK2)
    text(d, 268, 556, "SALES TREND", f_din(18), INK, spacing=0.8)
    text(d, 760, 538, "¥ 18,420", f_din(24), INK)
    for gy in (610, 650, 690, 730):
        line(d, [(270, gy), (830, gy)], LINE_SOFT, 1)
    pts = [(280, 716), (330, 700), (380, 710), (430, 670), (480, 684), (530, 644), (580, 656), (630, 622), (680, 638), (730, 604), (780, 616), (820, 590)]
    d.line([(sc(x), sc(y)) for x, y in pts], fill=CYAN, width=sc(2))
    for x, y in pts:
        d.ellipse((sc(x) - sc(2), sc(y) - sc(2), sc(x) + sc(2), sc(y) + sc(2)), fill=INK)
    text(d, 270, 744, "08:00", f_mono(6), "#777A74")
    text(d, 540, 744, "14:00", f_mono(6), "#777A74")
    text(d, 790, 744, "21:00", f_mono(6), "#777A74")

    # 运营备忘
    rect(d, (870, 520, 1260, 772), PANEL, INK, 1)
    text(d, 888, 536, "FIELD NOTES", f_mono(8), INK2, spacing=0.8)
    text(d, 964, 536, "运营备忘", f_cn(8), INK2)
    notes = [
        ("01", "先补低温奶", "库存 38，日均 12.4"),
        ("02", "整理端架", "啤酒与花生米同购最强"),
        ("03", "复核调价", "3 个 SKU 进价变化"),
    ]
    y = 574
    for num, title, sub in notes:
        text(d, 888, y, num, f_mono(8), CYAN_TEXT)
        text(d, 918, y - 4, title, f_song(16), INK)
        text(d, 918, y + 20, sub, f_cn(8), INK2)
        line(d, [(888, y + 40), (1240, y + 40)], LINE_SOFT, 1)
        y += 58
    seal(d, 1188, 704, 44, "千")

    # 页脚
    line(d, [(250, 796), (1260, 796)], INK, 1)
    text(d, 250, 806, "QIANSI / 102 SKU / 27,450 TICKETS / 83,794 ITEMS", f_mono(7), INK2, spacing=0.5)
    text(d, 1040, 806, "LOCAL SQLITE / NO CLOUD", f_mono(7), INK2, spacing=0.5)

    paper_texture(base).resize((1320, 840), Image.LANCZOS).save(ROOT / "home_qiansi.png")


def cashier():
    base = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(base)
    grid(d)
    wash_and_bamboo(d)
    sidebar(d, 1)
    topbar(d, "CASHIER", "收银", "02", "2026.12.01   /   SHIFT 01")

    text(d, 250, 76, "QIANSI CASHIER", f_mono(8), CYAN_TEXT, spacing=0.8)
    text(d, 362, 76, "千斯收银", f_cn(8), CYAN_TEXT)
    text(d, 244, 94, "收银", f_song(56), INK)
    text(d, 250, 168, "CURRENT RECEIPT OPERATIONS", f_din(14), INK2, spacing=1.4)
    seal(d, 1158, 84, 48, "千斯")
    text(d, 1080, 94, "TICKET NO.", f_mono(7), INK2, spacing=0.7)
    text(d, 1080, 108, "#W-20261201-001", f_mono(8), INK)

    # 扫码栏
    rect(d, (250, 194, 650, 234), PANEL, INK, 1)
    text(d, 264, 207, "SCAN / TYPE SKU", f_mono(7), INK2, spacing=0.7)
    rect(d, (664, 194, 774, 234), PANEL, INK, 1)
    text(d, 678, 207, "MANUAL", f_mono(7), INK, spacing=0.7)
    rect(d, (788, 194, 854, 234), PANEL, INK, 1)
    text(d, 800, 207, "× 1", f_din(14), INK)
    rect(d, (868, 194, 988, 234), CYAN, CYAN, 0)
    text(d, 884, 207, "ADD / 加入", f_cn(9, True), INK)
    text(d, 1004, 206, "F2 FOCUS", f_mono(6), INK2, spacing=0.7)
    text(d, 1004, 218, "ENTER ADD", f_mono(6), INK2, spacing=0.7)

    # 商品档案
    rect(d, (250, 260, 760, 772), PANEL, INK, 1)
    text(d, 268, 276, "PRODUCT INDEX", f_mono(8), CYAN_TEXT, spacing=0.8)
    text(d, 354, 276, "商品档案", f_cn(8), CYAN_TEXT)
    text(d, 268, 294, "PRODUCTS", f_din(18), INK, spacing=0.8)
    rect(d, (540, 280, 740, 312), PAPER, INK, 1)
    text(d, 552, 291, "SEARCH SKU / NAME", f_mono(6), INK2, spacing=0.6)
    line(d, [(268, 334), (740, 334)], INK, 1)
    for x, label in [(272, "SKU"), (340, "ITEM"), (570, "PRICE"), (650, "STOCK")]:
        text(d, x, 342, label, f_mono(6), INK2, spacing=0.7)
    rows = [
        ("S001", "青岛啤酒", "5.50", "17"),
        ("S002", "花生米", "4.00", "238"),
        ("S021", "奥利奥饼干", "7.50", "64"),
        ("S054", "蒙牛纯牛奶 250ml×10", "39.90", "31"),
        ("S013", "农夫山泉", "2.50", "120"),
        ("S004", "乐事薯片", "6.00", "48"),
    ]
    y = 368
    for i, (sku, name, price, stock) in enumerate(rows):
        if i == 2:
            rect(d, (268, y - 8, 740, y + 30), "#D9ECEA", "#D9ECEA", 0)
            rect(d, (268, y - 8, 271, y + 30), CYAN, CYAN, 0)
        text(d, 272, y, sku, f_mono(7), INK)
        text(d, 340, y - 3, name, f_cn(10), INK)
        text(d, 570, y, price, f_mono(7), INK)
        text(d, 650, y, stock, f_mono(7), INK2)
        text(d, 706, y, "ADD +", f_mono(6), CYAN_TEXT, spacing=0.4)
        line(d, [(272, y + 26), (740, y + 26)], LINE_SOFT, 1)
        y += 43
    text(d, 272, 738, "102 SKU / 6 VISIBLE / ACTIVE ONLY", f_mono(6), INK2, spacing=0.4)

    # 小票终端：墨黑 + 青线
    rect(d, (780, 260, 1260, 772), INK, INK, 0)
    rect(d, (780, 260, 1260, 263), CYAN, CYAN, 0)
    text(d, 802, 278, "CURRENT RECEIPT", f_mono(8), CYAN, spacing=1.0)
    text(d, 802, 296, "当前小票", f_song(22), CREAM)
    text(d, 1150, 278, "OPEN", f_mono(6), "#858985", spacing=0.8)
    line(d, [(802, 334), (1238, 334)], "#3D413D", 1)

    items = [
        ("S001", "青岛啤酒", "×2", "11.00"),
        ("S002", "花生米", "×1", "4.00"),
        ("S021", "奥利奥饼干", "×1", "7.50"),
    ]
    y = 354
    for sku, name, qty, amount in items:
        text(d, 802, y, sku, f_mono(7), "#8D928D")
        text(d, 846, y - 4, name, f_song(14), CREAM)
        text(d, 1100, y, qty, f_mono(7), "#B8BDB8")
        text(d, 1160, y, amount, f_mono(8), CREAM)
        line(d, [(802, y + 28), (1238, y + 28)], "#333733", 1)
        y += 48

    line(d, [(802, 510), (1238, 510)], "#4A4E4A", 1)
    text(d, 802, 526, "SUBTOTAL", f_mono(7), "#8D928D", spacing=0.7)
    text(d, 1150, 526, "22.50", f_mono(8), CREAM)
    text(d, 802, 550, "DISCOUNT", f_mono(7), "#8D928D", spacing=0.7)
    text(d, 1150, 550, "0.00", f_mono(8), CREAM)
    line(d, [(802, 578), (1238, 578)], "#4A4E4A", 1)
    text(d, 802, 594, "TOTAL", f_mono(8), CYAN, spacing=0.7)
    text(d, 850, 594, "合计", f_cn(8), CYAN)
    text(d, 1010, 580, "¥ 22.50", f_din(40), CREAM)

    rect(d, (802, 642, 1238, 700), CYAN, CYAN, 0)
    text(d, 824, 656, "CHECKOUT", f_din(18), INK, spacing=1.0)
    text(d, 944, 660, "结账", f_song(16), INK)
    text(d, 1146, 660, "ENTER", f_mono(7), "#005C5C", spacing=0.7)
    text(d, 802, 718, "HOLD / CLEAR / REMOVE ITEM", f_mono(6), "#858985", spacing=0.6)
    # 条码
    rng = random.Random(12)
    bx = 802
    for i in range(40):
        w = rng.choice([1, 1, 2, 3])
        if i % 5 != 0:
            d.rectangle([sc(bx), sc(746), sc(bx + w), sc(760)], fill="#B8BDB8")
        bx += w + 2

    line(d, [(250, 796), (1260, 796)], INK, 1)
    text(d, 250, 806, "LOCAL SQLITE / AUTO SAVE / QIANSI TERMINAL", f_mono(7), INK2, spacing=0.5)
    text(d, 1000, 806, "F8 CHECKOUT   /   ESC CANCEL", f_mono(7), INK2, spacing=0.4)

    paper_texture(base).resize((1320, 840), Image.LANCZOS).save(ROOT / "cashier_qiansi.png")


if __name__ == "__main__":
    home()
    cashier()
    print("saved", ROOT / "home_qiansi.png", ROOT / "cashier_qiansi.png")
