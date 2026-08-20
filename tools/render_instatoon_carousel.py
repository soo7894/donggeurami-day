"""Build two upload-ready 4:5 Instagram carousel variants from the comic panels."""

from math import ceil, cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
OUTPUT = ASSETS / "instatoon"
SOURCE = ASSETS / "episode-01-original-traced-v2.png"
FONT_FILE = ASSETS / "fonts" / "Gaegu-Bold.ttf"
SIGNATURE_FILE = ASSETS / "ssoo-smile-signature-mark.png"

# Square carousel slides keep the comic frame and title together in the profile grid.
CANVAS = (1080, 1080)
PANEL_BOUNDS = [
    (23, 24, 864, 438),
    (23, 459, 864, 885),
    (23, 907, 864, 1307),
    (23, 1330, 864, 1751),
]
INK = (40, 39, 34, 255)
PAPER = (248, 243, 233, 235)


def add_caption(
    canvas: Image.Image,
    text: str,
    xy: tuple[int, int],
    size: int,
    angle: float,
    *,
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
        fill=INK,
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
    scale = 4
    raw_points = []
    for step in range(241):
        t = 2 * pi * step / 240
        raw_points.append((16 * sin(t) ** 3, -(13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t))))
    min_x, max_x = min(x for x, _ in raw_points), max(x for x, _ in raw_points)
    min_y, max_y = min(y for _, y in raw_points), max(y for _, y in raw_points)
    padding = 3 * scale
    edge = size * scale
    stamp = Image.new("RGBA", (edge + padding * 2, edge + padding * 2), (0, 0, 0, 0))
    points = [
        (
            padding + (point_x - min_x) / (max_x - min_x) * edge,
            padding + (point_y - min_y) / (max_y - min_y) * edge,
        )
        for point_x, point_y in raw_points
    ]
    ImageDraw.Draw(stamp).line(points, fill=INK, width=2 * scale, joint="curve")
    stamp = stamp.resize((size + 6, size + 6), Image.Resampling.LANCZOS)
    canvas.alpha_composite(stamp, (xy[0] - 3, xy[1] - 3))


def panel_with_captions(index: int, source: Image.Image) -> Image.Image:
    left, top, right, bottom = PANEL_BOUNDS[index]
    panel = source.crop((left, top, right, bottom)).convert("RGBA")

    if index == 0:
        add_caption(panel, "아침에 일어나.", (520 - left, 330 - top), 31, 4)
    elif index == 1:
        add_caption(panel, "바쁘다 바빠", (36 - left, 594 - top), 31, 4)
        add_caption(panel, "청소도 하고,\n빨래도 하고.", (674 - left, 752 - top), 31, -4, line_spacing=7)
    elif index == 2:
        add_caption(panel, "책을 읽고,\n커피도 마시고.", (665 - left, 1086 - top), 31, -3, line_spacing=7)
    else:
        add_caption(panel, "오예!!\n어서와!!!", (560 - left, 1346 - top), 31, 5, centered=True, line_spacing=10)
        add_caption(panel, "제일 신나는 시간! 남편 퇴근", (65 - left, 1684 - top), 31, 1, paper_backing=True)
        # Original placement: lower-right area of the husband's torso.
        add_caption(panel, "남편", (631 - left, 1680 - top), 23, 0, centered=True)
        for heart_x in (420, 441, 462):
            add_outline_heart(panel, (heart_x - left, 1703 - top), 16)

    return panel


def square_frame(panel: Image.Image, index: int) -> Image.Image:
    """Give each original wide panel a generous square comic frame."""
    # Remove the original rectangular border completely before adding the new square one.
    inset = 10
    content = panel.crop((inset, inset, panel.width - inset, panel.height - inset))
    framed = Image.new("RGBA", (panel.width, panel.width), (248, 243, 233, 255))
    content_y = (framed.height - content.height) // 2
    # Fine-tune the two calmer compositions so their visual centers sit in the frame.
    content_x = {0: 30, 2: -35}.get(index, inset)
    framed.alpha_composite(content, (content_x, content_y))
    ImageDraw.Draw(framed).rectangle((1, 1, framed.width - 2, framed.height - 2), outline=INK, width=5)

    with Image.open(SIGNATURE_FILE) as opened:
        signature = opened.convert("RGBA")
    signature = signature.resize((78, round(signature.height * 78 / signature.width)), Image.Resampling.LANCZOS)
    framed.alpha_composite(signature, (framed.width - signature.width - 20, framed.height - signature.height - 17))
    return framed


def apply_paper_inside_panel(panel: Image.Image, texture: Image.Image) -> Image.Image:
    """Replace only the pale paper pixels, preserving ink and the original accent colors."""
    textured = texture.resize(panel.size, Image.Resampling.LANCZOS).convert("RGBA")
    result = panel.convert("RGBA")
    source_pixels = result.load()
    texture_pixels = textured.load()

    for y in range(result.height):
        for x in range(result.width):
            red, green, blue, alpha = source_pixels[x, y]
            lightest = max(red, green, blue)
            darkest = min(red, green, blue)
            neutral = lightest - darkest < 32
            if neutral and darkest > 200:
                blend = min(1.0, max(0.0, (darkest - 200) / 29))
                paper_red, paper_green, paper_blue, _ = texture_pixels[x, y]
                source_pixels[x, y] = (
                    round(red * (1 - blend) + paper_red * blend),
                    round(green * (1 - blend) + paper_green * blend),
                    round(blue * (1 - blend) + paper_blue * blend),
                    alpha,
                )
    return result


def brighten_cream_texture(texture: Image.Image) -> Image.Image:
    """Lift the cream paper without losing its subtle hand-made texture."""
    base = texture.convert("RGBA")
    ivory = Image.new("RGBA", base.size, (255, 253, 248, 255))
    return Image.blend(base, ivory, 0.18)


def make_slide(panel: Image.Image, background: Image.Image, slide_number: int) -> Image.Image:
    canvas = background.resize(CANVAS, Image.Resampling.LANCZOS).convert("RGBA")
    title_font = ImageFont.truetype(str(FONT_FILE), size=54)
    small_font = ImageFont.truetype(str(FONT_FILE), size=28)
    panel_width = 1000
    enlarged = panel.resize((panel_width, panel_width), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(enlarged)
    draw.text((34, 30), "동그라미의 하루", font=title_font, fill=INK)
    draw.text((842, 47), f"{slide_number:02d} / 04", font=small_font, fill=(91, 85, 77, 255))
    draw.line((28, 121, 972, 121), fill=(40, 39, 34, 68), width=2)
    panel_x = (CANVAS[0] - panel_width) // 2
    panel_y = (CANVAS[1] - panel_width) // 2

    shadow = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_draw.rounded_rectangle(
        (panel_x + 10, panel_y + 13, panel_x + panel_width + 10, panel_y + panel_width + 13),
        radius=7,
        fill=(68, 55, 39, 35),
    )
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))
    canvas.alpha_composite(enlarged, (panel_x, panel_y))

    return canvas.convert("RGB")


def make_contact_sheet(slides: list[Image.Image], background: Image.Image, title: str, output: Path) -> None:
    sheet = background.resize((1200, 1425), Image.Resampling.LANCZOS).convert("RGBA")
    draw = ImageDraw.Draw(sheet)
    title_font = ImageFont.truetype(str(FONT_FILE), size=58)
    note_font = ImageFont.truetype(str(FONT_FILE), size=30)
    draw.text((58, 42), title, font=title_font, fill=INK)
    draw.text((63, 111), "인스타툰 4장 · 모든 컷 오른쪽 아래 서명", font=note_font, fill=(91, 85, 77, 255))
    positions = [(60, 180), (625, 180), (60, 810), (625, 810)]
    for slide, (x, y) in zip(slides, positions):
        preview = slide.resize((515, 515), Image.Resampling.LANCZOS)
        sheet.alpha_composite(preview.convert("RGBA"), (x, y))
    sheet.convert("RGB").save(output, optimize=True)


with Image.open(SOURCE) as opened:
    original = opened.convert("RGBA")

variants = {
    "warm": (OUTPUT / "background-warm.png", "밝은 크림"),
    "sage": (OUTPUT / "background-sage.png", "버전 2 · 차분한 세이지"),
}

panels = [square_frame(panel_with_captions(index, original), index) for index in range(4)]
for name, (background_path, title) in variants.items():
    with Image.open(background_path) as opened:
        background = opened.convert("RGBA")
    if name == "warm":
        background = brighten_cream_texture(background)
    textured_panels = [apply_paper_inside_panel(panel, background) for panel in panels]
    slides = [make_slide(panel, background, index + 1) for index, panel in enumerate(textured_panels)]
    for index, slide in enumerate(slides, start=1):
        slide.save(OUTPUT / name / f"{index:02d}.jpg", quality=95, optimize=True)
    make_contact_sheet(slides, background, title, OUTPUT / f"preview-{name}.jpg")

print(OUTPUT)
