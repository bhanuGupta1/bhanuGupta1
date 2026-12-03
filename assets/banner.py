"""Builds banner-dark.svg and banner-light.svg. Run: python assets/banner.py"""
import math
from pathlib import Path

W, H = 1200, 320
OUT = Path(__file__).parent

THEMES = {
    "dark": dict(
        bg1="#060d24", bg2="#0d2350", glow="#22d3ee", grid="#22d3ee", grid_op=0.07,
        ink="#f8fafc", sub="#cbd5e1", muted="#94a3b8", accent="#22d3ee",
        top="#16306a", left="#0c1d47", right="#081534", edge="#22d3ee", label="#a5f3fc",
        hero_top="#22d3ee", hero_left="#0891b2", hero_right="#0e7490", hero_label="#06283d",
    ),
    "light": dict(
        bg1="#f8fafc", bg2="#e6eef8", glow="#38bdf8", grid="#0f172a", grid_op=0.06,
        ink="#0f172a", sub="#334155", muted="#64748b", accent="#0369a1",
        top="#ffffff", left="#dbe5f1", right="#c3d2e4", edge="#0891b2", label="#0f172a",
        hero_top="#0891b2", hero_left="#0e7490", hero_right="#155e75", hero_label="#ffffff",
    ),
}

# (x, y, radius, height, label); y is the base centre on the floor.
NODES = [
    (730, 250, 36, 30, "TESTS"),
    (850, 290, 36, 24, "CLOUD"),
    (1085, 268, 38, 34, "API"),
    (1118, 160, 44, 26, "SECURITY"),
    (790, 140, 34, 22, "DATA"),
]
HERO = (955, 222, 56, 30, "AI")
HERO_LAYERS = 3
LAYER_GAP = 14
LINKS = [(0, 5), (1, 5), (2, 5), (3, 5), (4, 5), (0, 1), (3, 2)]


def hexagon(cx, cy, r):
    return [(cx + r * math.cos(math.radians(a)), cy + r * 0.5 * math.sin(math.radians(a)))
            for a in range(0, 360, 60)]


def pts(points):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def prism(node, t, hero=False):
    x, y, r, h, label = node
    base, top = hexagon(x, y, r), hexagon(x, y - h, r)
    c = {k: t[("hero_" if hero else "") + k] for k in ("top", "left", "right", "label")}
    # Vertices 0..5 run clockwise from the right; 0,1,2,3 are the visible front edges.
    faces = [
        (base[0], base[1], top[1], top[0], c["right"]),
        (base[1], base[2], top[2], top[1], c["left"]),
        (base[2], base[3], top[3], top[2], c["left"]),
    ]
    out = ["<g>"]
    out += [f'<polygon points="{pts(f[:4])}" fill="{f[4]}" stroke="{t["edge"]}" stroke-opacity=".55" stroke-width="1"/>'
            for f in faces]
    out.append(f'<polygon points="{pts(top)}" fill="{c["top"]}" stroke="{t["edge"]}" stroke-width="1.2"/>')
    size = 15 if hero else 9
    out.append(f'<text x="{x}" y="{y - h + size * 0.35:.1f}" text-anchor="middle" font-size="{size}" '
               f'font-weight="700" letter-spacing="1.5" fill="{c["label"]}" class="mono">{label}</text>')
    out.append("</g>")
    return "\n".join(out)

