"""Builds the tilted project cards in assets/work/. Run: python assets/cards.py <screenshot dir>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1200, 675
OUT = Path(__file__).parent / "work"
CARDS = {
    "proofhire": "proofhire.png",
    "injection": "injection.png",
    "atdelay": "atdelay-model.png",
    "qa": "qa-postman.png",
}


def coeffs(dst, src):
    # PIL's PERSPECTIVE maps output pixels back to input pixels, so solve dst -> src.
    rows = []
    for (x, y), (u, v) in zip(dst, src):
        rows.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        rows.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    return np.linalg.solve(np.array(rows, float), np.array(src, float).reshape(8))


def stage():
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(0, 1, W)[None, :]
    top, bottom = np.array([13, 35, 80]), np.array([6, 13, 36])
    rgb = top * (1 - y)[..., None] + bottom * y[..., None]
    glow = np.exp(-(((x - 0.55) / 0.45) ** 2 + ((y - 0.35) / 0.5) ** 2))[..., None]
    rgb = rgb + glow * np.array([34, 211, 238]) * 0.18
    return Image.fromarray(rgb.clip(0, 255).astype("uint8")).convert("RGBA")


def card(src, dest):
    shot = Image.open(src).convert("RGBA")
    shot.thumbnail((940, 560))
    w, h = shot.size
    mask = Image.new("L", shot.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), 14, fill=255)
    shot.putalpha(mask)

    # Turned slightly to the right: the far (right) edge is shorter and pushed back.
    x0, y0 = (W - w) // 2 - 20, (H - h) // 2 + 6
    dx, dy = int(w * 0.06), int(h * 0.06)
    quad = [(x0, y0), (x0 + w - dx, y0 + dy), (x0 + w - dx, y0 + h - dy), (x0, y0 + h)]
    tilted = shot.transform((W, H), Image.Transform.PERSPECTIVE,
                            coeffs(quad, [(0, 0), (w, 0), (w, h), (0, h)]).tolist(), Image.Resampling.BICUBIC)

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).polygon([(x + 18, y + 26) for x, y in quad], fill=(0, 0, 0, 150))
    base = stage()
    base.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(22)))
    base.alpha_composite(tilted)
    base.convert("RGB").save(dest, optimize=True)


if __name__ == "__main__":
    shots = Path(sys.argv[1])
    OUT.mkdir(exist_ok=True)
    for name, file in CARDS.items():
        card(shots / file, OUT / f"{name}.png")
