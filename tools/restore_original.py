"""Create a non-generative restoration that preserves every source stroke."""

from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter, ImageOps


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets" / "original-sketch.png"
OUTPUT = ROOT / "assets" / "original-sketch-faithful.png"


with Image.open(SOURCE) as source:
    image = ImageOps.exif_transpose(source).convert("RGB")

    # Upscale without inventing shapes, then gently correct the photographed page.
    image = image.resize((image.width * 3, image.height * 3), Image.Resampling.LANCZOS)
    image = ImageEnhance.Color(image).enhance(0.82)
    image = ImageEnhance.Brightness(image).enhance(1.07)
    image = ImageEnhance.Contrast(image).enhance(1.10)
    image = image.filter(ImageFilter.UnsharpMask(radius=1.1, percent=72, threshold=4))

    image.save(OUTPUT, optimize=True)

print(OUTPUT)
