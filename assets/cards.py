"""Builds the tilted, animated project cards in assets/work/. Run: python assets/cards.py <screenshot dir>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1200, 675
OUT = Path(__file__).parent / "work"
FONT = "C:/Windows/Fonts/consolab.ttf"
CYAN = (34, 211, 238)
# Screens play in order; the last one is the result and holds longest.
CARDS = {
    "proofhire": (["proofhire.png", "ph-2.png", "ph-3.png"], "4 HIDDEN INSTRUCTIONS CAUGHT"),
    "injection": (["inj-1.png", "inj-2.png"], "RISK 100/100 · BLOCKED"),
    "atdelay": (["atdelay-model.png"], "R² 0.866 · LIVE GTFS-RT"),
    "qa": (["qa-postman.png"], "47/47 ASSERTIONS PASS"),
}
HOLD, RESULT_HOLD, FADE, SHEEN = 1400, 2600, 6, 12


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
    rgb = rgb + glow * np.array(CYAN) * 0.18
    return Image.fromarray(rgb.clip(0, 255).astype("uint8")).convert("RGBA")


def window(src):
    """Screenshot with a browser title bar, rounded corners and a cyan rim, before tilting."""
    shot = Image.open(src).convert("RGBA")
    shot.thumbnail((940, 528))
    w, h = shot.size
    bar = 26
    win = Image.new("RGBA", (w, h + bar), (15, 23, 42, 255))
    win.paste(shot, (0, bar))
    d = ImageDraw.Draw(win)
    for i, c in enumerate([(248, 113, 113), (251, 191, 36), (52, 211, 153)]):
        d.ellipse((14 + i * 18, 8, 24 + i * 18, 18), fill=c)
    mask = Image.new("L", win.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h + bar - 1), 14, fill=255)
    win.putalpha(mask)
    ImageDraw.Draw(win).rounded_rectangle((0, 0, w - 1, h + bar - 1), 14, outline=CYAN + (150,), width=2)
    return win


def place(win):
    w, h = win.size
    x0, y0 = (W - w) // 2 - 20, (H - h) // 2 - 8
    dx, dy = int(w * 0.06), int(h * 0.06)
    # Turned slightly to the right: the far (right) edge is shorter and pushed back.
    return [(x0, y0), (x0 + w - dx, y0 + dy), (x0 + w - dx, y0 + h - dy), (x0, y0 + h)]


def tilt(img, quad):
    w, h = img.size
    return img.transform((W, H), Image.Transform.PERSPECTIVE,
                         coeffs(quad, [(0, 0), (w, 0), (w, h), (0, h)]).tolist(), Image.Resampling.BICUBIC)


def pill(base, text):
    font = ImageFont.truetype(FONT, 22)
    d = ImageDraw.Draw(base)
    tw = d.textlength(text, font=font)
    x, y = 54, H - 74
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    o = ImageDraw.Draw(overlay)
    o.rounded_rectangle((x, y, x + tw + 52, y + 44), 22, fill=(6, 13, 36, 225), outline=CYAN + (200,), width=2)
    o.ellipse((x + 16, y + 17, x + 26, y + 27), fill=CYAN + (255,))
    o.text((x + 36, y + 9), text, font=font, fill=(230, 250, 255, 255))
    base.alpha_composite(overlay)


def sheen(quad, phase):
    """A soft diagonal highlight crossing the card; phase runs 0..1."""
    band = Image.new("L", (W, H), 0)
    cx = int(-300 + phase * (W + 600))
    ImageDraw.Draw(band).polygon([(cx, 0), (cx + 120, 0), (cx - 80, H), (cx - 200, H)], fill=70)
    band = band.filter(ImageFilter.GaussianBlur(30))
    card = Image.new("L", (W, H), 0)
    ImageDraw.Draw(card).polygon(quad, fill=255)
    alpha = Image.fromarray(np.minimum(np.array(band), np.array(card)))
    layer = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    layer.putalpha(alpha)
    return layer


def compose(win, quad, label):
    base = stage()
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).polygon([(x + 18, y + 26) for x, y in quad], fill=(0, 0, 0, 150))
    base.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(22)))
    base.alpha_composite(tilt(win, quad))
    pill(base, label)
    return base


def card(shots, files, label, dest):
    wins = [window(shots / f) for f in files]
    quad = place(wins[0])
    states = [compose(win, quad, label) for win in wins]
    frames, durations = [], []
    for i, s in enumerate(states):
        if i:
            for k in range(1, FADE + 1):
                frames.append(Image.blend(states[i - 1], s, k / (FADE + 1)))
                durations.append(60)
        last = i == len(states) - 1
        frames.append(s)
        durations.append(RESULT_HOLD if last else HOLD)
    for k in range(SHEEN):
        f = states[-1].copy()
        f.alpha_composite(sheen(quad, k / (SHEEN - 1)))
        frames.append(f)
        durations.append(55)
    frames = [f.convert("RGB") for f in frames]
    frames[0].save(dest, save_all=True, append_images=frames[1:], duration=durations, loop=0, quality=82, method=6)


if __name__ == "__main__":
    shots = Path(sys.argv[1])
    OUT.mkdir(exist_ok=True)
    for name, (files, label) in CARDS.items():
        card(shots, files, label, OUT / f"{name}.webp")
