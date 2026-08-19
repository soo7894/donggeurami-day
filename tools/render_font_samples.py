from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "font-samples.png"

PAPER = "#f7f1e7"
CARD = "#fffdf8"
INK = "#191713"
MUTED = "#766f64"
LINE = "#d8cebf"

LABEL_FONT = ROOT / "assets" / "fonts" / "Gaegu-Bold.ttf"
SAMPLES = [
    ("01", "Gaegu", ROOT / "assets" / "fonts" / "Gaegu-Bold.ttf", 52),
    ("02", "Dongle", ROOT / "assets" / "font-samples" / "dongle" / "Dongle-Bold.ttf", 78),
    ("03", "Gamja Flower", ROOT / "assets" / "font-samples" / "gamja-flower" / "GamjaFlower-Regular.ttf", 50),
    ("04", "Nanum Pen Script", ROOT / "assets" / "font-samples" / "nanum-pen-script" / "NanumPenScript-Regular.ttf", 59),
    ("05", "Hi Melody", ROOT / "assets" / "font-samples" / "hi-melody" / "HiMelody-Regular.ttf", 54),
]


def heart(draw: ImageDraw.ImageDraw, x: int, y: int, size: int = 18) -> None:
    points = [
        (x, y + size // 3),
        (x + size // 4, y),
        (x + size // 2, y + size // 4),
        (x + size * 3 // 4, y),
        (x + size, y + size // 3),
        (x + size // 2, y + size),
        (x, y + size // 3),
    ]
    draw.line(points, fill=INK, width=3, joint="curve")


canvas = Image.new("RGB", (1200, 1450), PAPER)
draw = ImageDraw.Draw(canvas)
title_font = ImageFont.truetype(LABEL_FONT, 70)
intro_font = ImageFont.truetype(LABEL_FONT, 31)
name_font = ImageFont.truetype(LABEL_FONT, 29)
meta_font = ImageFont.truetype(LABEL_FONT, 23)

draw.text((74, 58), "무료 한글 글씨체 5종", font=title_font, fill=INK)
draw.text(
    (78, 145),
    "모두 SIL Open Font License 1.1 · 같은 문장으로 비교했어요.",
    font=intro_font,
    fill=MUTED,
)

card_top = 215
card_height = 224
for index, (number, name, font_path, font_size) in enumerate(SAMPLES):
    top = card_top + index * 236
    draw.rounded_rectangle((70, top, 1130, top + card_height), radius=28, fill=CARD, outline=LINE, width=2)
    draw.text((104, top + 24), number, font=name_font, fill=MUTED)
    draw.text((166, top + 24), name, font=name_font, fill=INK)
    draw.text((890, top + 28), "SIL OFL 1.1", font=meta_font, fill=MUTED)

    sample_font = ImageFont.truetype(font_path, font_size)
    baseline = top + 78
    draw.text((104, baseline), "바쁘다 바빠", font=sample_font, fill=INK)
    second_line = "제일 신나는 시간! 남편 퇴근"
    second_y = baseline + 66
    draw.text((104, second_y), second_line, font=sample_font, fill=INK)
    bbox = draw.textbbox((104, second_y), second_line, font=sample_font)
    heart_x = min(bbox[2] + 16, 1045)
    for offset in (0, 25, 50):
        heart(draw, heart_x + offset, second_y + 18, 17)

draw.text(
    (78, 1402),
    "Google Fonts 공식 배포본으로 제작 · 글꼴 파일과 라이선스 원문을 함께 확인할 수 있어요.",
    font=meta_font,
    fill=MUTED,
)

canvas.save(OUTPUT, optimize=True)
print(OUTPUT)
