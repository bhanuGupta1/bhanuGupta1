"""Renders assets/work/film.webp: a year of contributions played back week by week. Run: python assets/film.py"""
import json
import math
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).parent
W, H = 1200, 420
NAVY, DEEP, CYAN, INK, MUTED = (13, 35, 80), (6, 13, 36), (34, 211, 238), (248, 250, 252), (148, 163, 184)
FONTS = ("C:/Windows/Fonts/consolab.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf")


def font(size):
    for f in FONTS:
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    raise FileNotFoundError("no monospace font found")


def backdrop():
    img = Image.new("RGB", (W, H), DEEP)
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(NAVY[i] * (1 - k) + DEEP[i] * k) for i in range(3)))
    for x in range(0, W, 40):
        d.line([(x, 120), (x, H - 60)], fill=(18, 40, 84))
    return img


def frame(base, weeks, shown, total, start, end, big, small):
    img = base.copy()
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    d, g = ImageDraw.Draw(img), ImageDraw.Draw(glow)
    peak = max(max(weeks), 1)
    bw = (W - 120) / len(weeks)
    for i in range(shown):
        h = 6 + 220 * math.log1p(weeks[i]) / math.log1p(peak) if weeks[i] else 2
        x0, x1 = 60 + i * bw + 2, 60 + (i + 1) * bw - 2
        colour = CYAN if i == shown - 1 else (8, 126, 164)
        d.rectangle((x0, H - 60 - h, x1, H - 60), fill=colour)
        if i == shown - 1:
            g.rectangle((x0 - 4, H - 64 - h, x1 + 4, H - 56), fill=CYAN)
    img = Image.blend(img, Image.composite(glow, img, glow.convert("L")).filter(ImageFilter.GaussianBlur(10)), .35)
    d = ImageDraw.Draw(img)
    d.text((60, 40), "A YEAR IN COMMITS", font=small, fill=MUTED)
    d.text((60, 66), f"{total:,} contributions", font=big, fill=INK)
    d.text((W - 60, 48), f"{start:%b %Y}  ->  {end:%b %Y}", font=small, fill=CYAN, anchor="ra")
    d.line([(60, H - 58), (W - 60, H - 58)], fill=(34, 211, 238), width=1)
    return img


def render():
    stats = json.loads((OUT / "stats.json").read_text(encoding="utf-8"))
    daily = stats["daily"][-364:]
    weeks = [sum(d["count"] for d in daily[i:i + 7]) for i in range(0, 364, 7)]
    start, end = date.fromisoformat(daily[0]["date"]), date.fromisoformat(daily[-1]["date"])
    base, big, small = backdrop(), font(44), font(20)
    frames, durations, running = [], [], 0
    for i in range(1, len(weeks) + 1):
        running += weeks[i - 1]
        frames.append(frame(base, weeks, i, running, start, end, big, small))
        durations.append(70)
    durations[-1] = 3000
    (OUT / "work").mkdir(exist_ok=True)
    frames[0].save(OUT / "work" / "film.webp", save_all=True, append_images=frames[1:], duration=durations,
                   loop=0, quality=80, method=6)


if __name__ == "__main__":
    render()
