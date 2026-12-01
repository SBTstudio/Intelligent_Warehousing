"""生成 Qt 当前界面 vs 千斯设计目标的对比复盘图。"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
CURRENT = ROOT.parents[1] / "screenshots" / "20-home-qiansi.png"
TARGET = ROOT / "home_qiansi.png"
OUT = ROOT / "ui-review.png"

W, H = 1800, 1120
BG = "#E8E8E2"
INK = "#101110"
MUTED = "#4A4C48"
LINE = "#B6B8B3"
CYAN = "#14D0D0"
RED = "#B01F14"
FONT_CN = "/System/Library/Fonts/Hiragino Sans GB.ttc"
FONT_SONG = "/System/Library/Fonts/Supplemental/Songti.ttc"
FONT_DIN = "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"
FONT_MONO = "/System/Library/Fonts/SFNSMono.ttf"


def f_cn(size: int, bold: bool = False):
    return ImageFont.truetype(FONT_CN, size, index=2 if bold else 0)


def f_song(size: int):
    return ImageFont.truetype(FONT_SONG, size, index=0)


def f_din(size: int):
    return ImageFont.truetype(FONT_DIN, size)


def f_mono(size: int):
    return ImageFont.truetype(FONT_MONO, size)


def text(d, xy, value, font, fill=INK, anchor="la"):
    d.text(xy, value, font=font, fill=fill, anchor=anchor)


def line(d, xy, fill=LINE, width=1):
    d.line(xy, fill=fill, width=width)


def fit(path: Path, box_w: int, box_h: int) -> Image.Image:
    image = Image.open(path).convert("RGB")
    ratio = min(box_w / image.width, box_h / image.height)
    return image.resize((int(image.width * ratio), int(image.height * ratio)), Image.Resampling.LANCZOS)


img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

# header
text(d, (40, 30), "千斯仓储 / UI 复盘", f_song(34), INK)
text(d, (42, 74), "CURRENT QT  ×  TARGET DESIGN", f_mono(11), MUTED)
line(d, [(40, 102), (1760, 102)], INK, 1)

# images
left = fit(CURRENT, 820, 522)
right = fit(TARGET, 820, 522)
left_xy = (40, 130)
right_xy = (940, 130)
img.paste(left, left_xy)
img.paste(right, right_xy)
d.rectangle([left_xy[0], left_xy[1], left_xy[0] + left.width, left_xy[1] + left.height], outline=INK, width=2)
d.rectangle([right_xy[0], right_xy[1], right_xy[0] + right.width, right_xy[1] + right.height], outline=INK, width=2)
text(d, (40, 108), "01 / CURRENT QT", f_mono(10), RED)
text(d, (940, 108), "02 / TARGET", f_mono(10), CYAN)

# numbered callouts on current (scale 820/1320 = .6212)
sx, sy = left.width / 1320, left.height / 840

def mark(n, x, y):
    cx, cy = left_xy[0] + x * sx, left_xy[1] + y * sy
    d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=BG, outline=RED, width=2)
    text(d, (cx, cy - 1), str(n), f_din(17), RED, anchor="mm")

mark(1, 360, 245)   # stat card top lines
mark(2, 560, 330)   # cards
mark(3, 660, 620)   # empty area
mark(4, 280, 100)   # title
mark(5, 600, 150)   # background
mark(6, 58, 288)    # nav

# notes
notes = [
    ("01", "信号青用得太散", "当前：四张卡片顶部 + 导航选中 + 按钮 + 输入焦点都在用青色。", "改：只保留一个主动作、一个当前导航、一个图表线；卡片顶部青线全部去掉。"),
    ("02", "卡片感太重", "当前：四个等宽数据卡 + 三张等宽步骤卡，像普通后台。", "改：数据条改成开放式编辑网格；步骤改成一条编号列表，减少边框盒子。"),
    ("03", "缺少墨块", "当前：整页几乎都是浅色，只有左侧黑脊，没有视觉重心。", "改：加入一块深色「今日流水 / 系统状态」面板，形成纸/墨对比。"),
    ("04", "标题层级不够", "当前：主标题 30px，英文微标签缺失，信息层级平。", "改：宋体主标题 48–56px，加 8–10px 英文微标签和编号。"),
    ("05", "纸面太平", "当前：纯色 #E8E8E2，缺少纸纹、网格、等高线。", "改：极轻纸纹 + 30px 工程网格 + 低对比等高线，不要纹理抢正文。"),
    ("06", "字体不够工业", "当前：标签仍是普通黑体，数字没有窄体/等宽感。", "改：标签用 mono 大写；数字用 DIN/Barlow Condensed；正文黑体。"),
]
y = 690
for i, (num, title, current, improve) in enumerate(notes):
    col = 40 if i < 3 else 920
    row = 690 + (i % 3) * 132
    text(d, (col, row), num, f_din(24), RED)
    text(d, (col + 42, row - 2), title, f_cn(16, True), INK)
    text(d, (col + 42, row + 26), current, f_cn(11), MUTED)
    text(d, (col + 42, row + 50), improve, f_cn(11), INK)
    line(d, [(col, row + 82), (col + 820, row + 82)], LINE, 1)

# palette strip
py = 1060
text(d, (40, py - 28), "PALETTE / 只用纸、墨、一个信号色", f_mono(10), MUTED)
colors = [("PAPER", "#E8E8E2", INK), ("LAYER", "#F2F2EC", INK), ("INK", "#101110", "#F5F5F0"), ("SIGNAL", "#14D0D0", "#101110"), ("CYAN INK", "#006A6A", "#F5F5F0"), ("ALERT", "#B01F14", "#F5F5F0")]
x = 40
for name, hexv, fg in colors:
    d.rectangle([x, py, x + 155, py + 34], fill=hexv, outline=INK if name != "INK" else LINE, width=1)
    text(d, (x + 8, py + 8), name + "  " + hexv, f_mono(8), fg)
    x += 165

img.save(OUT)
print("saved", OUT)
