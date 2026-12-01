"""生成浅色旧版 vs 深色新版对比图。"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "ui-light-vs-dark.png"
W, H = 1760, 900
BG = "#191919"
INK = "#F2F2F2"
MUTED = "#A6A6A6"
CYAN = "#14D0D0"
FONT_CN = "/System/Library/Fonts/Hiragino Sans GB.ttc"
FONT_DIN = "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"
FONT_SONG = "/System/Library/Fonts/Supplemental/Songti.ttc"


def f_cn(size, bold=False):
    return ImageFont.truetype(FONT_CN, size, index=2 if bold else 0)


def f_din(size):
    return ImageFont.truetype(FONT_DIN, size)


def f_song(size):
    return ImageFont.truetype(FONT_SONG, size, index=0)


def fit(path, bw, bh):
    im = Image.open(path).convert("RGB")
    r = min(bw / im.width, bh / im.height)
    return im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)


img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
d.text((40, 28), "千斯仓储 / 深色校正", font=f_song(34), fill=INK)
d.text((42, 76), "BEFORE  LIGHT  ×  AFTER  DARK", font=f_din(14), fill=MUTED)
d.line([(40, 104), (1720, 104)], fill=(60, 60, 60), width=1)

left = fit("/tmp/qiansi_home3.png", 820, 520)
right = fit("/tmp/qiansi_dark_home.png", 820, 520)
img.paste(left, (40, 130))
img.paste(right, (900, 130))
d.rectangle([40, 130, 40 + left.width, 130 + left.height], outline=(200, 200, 200), width=1)
d.rectangle([900, 130, 900 + right.width, 130 + right.height], outline=CYAN, width=2)
d.text((40, 106), "01 / LIGHT PAPER", font=f_din(12), fill="#8A8D88")
d.text((900, 106), "02 / DARK CHARCOAL", font=f_din(12), fill=CYAN)

notes = [
    ("背景", "#E8E8E2 纸灰", "#191919 暖炭黑"),
    ("面板", "#F2F2EC", "#1F1F22"),
    ("细线", "#C9CBC5", "#35373C"),
    ("正文", "#101110", "#F2F2F2"),
    ("信号", "青色分散", "青色集中 + 白按钮"),
]
y = 700
for title, before, after in notes:
    d.text((40, y), title, font=f_cn(15, True), fill=INK)
    d.text((120, y), "→", font=f_din(13), fill=MUTED)
    d.text((150, y - 2), before, font=f_cn(12), fill=MUTED)
    d.text((470, y - 2), "→", font=f_din(13), fill=MUTED)
    d.text((500, y - 2), after, font=f_cn(12), fill=CYAN)
    y += 38

img.save(OUT)
print("saved", OUT)
