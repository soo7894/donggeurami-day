"""Extract the artist's original ink pixels and arrange them as four webtoon panels."""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets" / "original-sketch.png"
OUTPUT = ROOT / "assets" / "episode-01-original-pixels.png"

WIDTH, HEIGHT = 900, 1800
PANEL_HEIGHT = 420
GUTTER = 28
TOP = 18
PAPER = (247, 241, 230, 255)
INK = (40, 39, 34, 255)

# The four physical drawing sheets, in the story's reading order.
CROPS = (
    (0, 20, 185, 154),     # wake up
    (0, 165, 266, 372),    # laundry / rushing
    (242, 28, 562, 172),   # book and tea
    (330, 150, 562, 419),  # excited reunion
)


def extract_ink(source: Image.Image, box: tuple[int, int, int, int]) -> Image.Image:
    crop = source.crop(box)
    gray = ImageOps.grayscale(crop)

    # Divide out the photographed paper lighting; this leaves the actual dark ink.
    background = gray.filter(ImageFilter.GaussianBlur(radius=14))
    gray_data = np.asarray(gray, dtype=np.float32)
    background_data = np.asarray(background, dtype=np.float32)
    normalized_data = np.clip((gray_data / np.maximum(background_data, 1)) * 255, 0, 255)
    normalized = Image.fromarray(normalized_data.astype(np.uint8), mode="L")
    alpha = normalized.point(lambda value: max(0, min(255, (214 - value) * 6)))
    alpha = alpha.filter(ImageFilter.GaussianBlur(radius=0.25))

    bounds = alpha.getbbox()
    if not bounds:
        raise RuntimeError(f"No ink detected in crop {box}")

    alpha = alpha.crop(bounds)
    ink = Image.new("RGBA", alpha.size, INK)
    ink.putalpha(alpha)
    return ink


with Image.open(SOURCE) as opened:
    source = ImageOps.exif_transpose(opened).convert("RGB")

canvas = Image.new("RGBA", (WIDTH, HEIGHT), PAPER)
draw = ImageDraw.Draw(canvas)

for index, crop_box in enumerate(CROPS):
    y = TOP + index * (PANEL_HEIGHT + GUTTER)
    draw.rectangle((24, y, WIDTH - 24, y + PANEL_HEIGHT), outline=INK, width=4)

    art = extract_ink(source, crop_box)
    max_width = WIDTH - 132
    max_height = PANEL_HEIGHT - 72
    scale = min(max_width / art.width, max_height / art.height)
    size = (max(1, round(art.width * scale)), max(1, round(art.height * scale)))
    art = art.resize(size, Image.Resampling.LANCZOS)

    x = (WIDTH - art.width) // 2
    art_y = y + (PANEL_HEIGHT - art.height) // 2
    canvas.alpha_composite(art, (x, art_y))

canvas.convert("RGB").save(OUTPUT, optimize=True)
print(OUTPUT)
