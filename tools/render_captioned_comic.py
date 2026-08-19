"""Render the shareable comic image with OFL-licensed Gaegu captions."""

from pathlib import Path
from math import ceil

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets" / "episode-01-original-traced-v2.png"
FONT_FILE = ROOT / "assets" / "fonts" / "Gaegu-Bold.ttf"
OUTPUT = ROOT / "assets" / "episode-01-original-captioned.png"

INK = (40, 39, 34, 255)
ACCENT = (200, 86, 68, 255)
PAPER = (248, 243, 233, 235)


def add_caption(
    canvas: Image.Image,
    text: str,
    xy: tuple[int, int],
    size: int,
    angle: float,
    color: tuple[int, int, int, int] = INK,
    centered: bool = False,
    paper_backing: bool = False,
    line_spacing: int = -2,
) -> None:
    font = ImageFont.truetype(str(FONT_FILE), size=size)
    probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    box = probe.multiline_textbbox((0, 0), text, font=font, spacing=line_spacing, align="center")
    width = ceil(box[2] - box[0] + 24)
    height = ceil(box[3] - box[1] + 18)
    label = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(label)
    if paper_backing:
        draw.rounded_rectangle((0, 0, width - 1, height - 1), radius=height // 3, fill=PAPER)
    draw.multiline_text(
        (width // 2, height // 2 - 1),
        text,
        font=font,
        fill=color,
        anchor="mm",
        align="center",
        spacing=line_spacing,
    )
    label = label.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    x, y = xy
    if centered:
        x -= label.width // 2
    canvas.alpha_composite(label, (x, y))


def add_outline_heart(canvas: Image.Image, xy: tuple[int, int], size: int = 16) -> None:
    """Draw a tiny uneven outline heart without relying on a font glyph."""
    x, y = xy
    points = [
        (x + size // 2, y + size),
        (x + 1, y + size // 2),
        (x + 1, y + size // 4),
        (x + size // 4, y),
        (x + size // 2, y + size // 4),
        (x + size * 3 // 4, y),
        (x + size - 1, y + size // 4),
        (x + size - 1, y + size // 2),
        (x + size // 2, y + size),
    ]
    draw = ImageDraw.Draw(canvas)
    draw.line(points, fill=INK, width=2, joint="curve")


with Image.open(SOURCE) as opened:
    canvas = opened.convert("RGBA")

# Positions mirror the captions on the four physical drawings.
add_caption(canvas, "아침에 일어나.", (520, 330), 31, 4)
add_caption(canvas, "바쁘다 바빠", (36, 594), 31, 4)
add_caption(canvas, "청소도 하고,\n빨래도 하고.", (674, 752), 31, -4, line_spacing=7)
add_caption(canvas, "책을 읽고,\n커피도 마시고.", (665, 1086), 31, -3, line_spacing=7)
add_caption(canvas, "오예!!\n남편 왔다!!!", (560, 1350), 31, 5, INK, centered=True, line_spacing=7)
add_caption(
    canvas,
    "제일 신나는 시간! 남편 퇴근",
    (430, 1692),
    31,
    1,
    INK,
    centered=False,
    paper_backing=True,
)
for heart_x in (785, 806, 827):
    add_outline_heart(canvas, (heart_x, 1711), 16)

canvas.convert("RGB").save(OUTPUT, optimize=True)
print(OUTPUT)
