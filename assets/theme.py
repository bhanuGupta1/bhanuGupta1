"""Shared palette, isometric shapes and SVG boilerplate for every generated asset."""
import math
from pathlib import Path

OUT = Path(__file__).parent

THEMES = {
    "dark": dict(
        bg1="#060d24", bg2="#0d2350", glow="#22d3ee", grid="#22d3ee", grid_op=0.07,
        ink="#f8fafc", sub="#cbd5e1", muted="#94a3b8", accent="#22d3ee", rule="#1e3a8a",
        top="#16306a", left="#0c1d47", right="#081534", edge="#22d3ee", label="#a5f3fc",
        hero_top="#22d3ee", hero_left="#0891b2", hero_right="#0e7490", hero_label="#06283d",
        good="#34d399", bad="#f87171",
    ),
    "light": dict(
        bg1="#f8fafc", bg2="#e6eef8", glow="#38bdf8", grid="#0f172a", grid_op=0.06,
        ink="#0f172a", sub="#334155", muted="#475569", accent="#0369a1", rule="#cbd5e1",
        top="#ffffff", left="#dbe5f1", right="#c3d2e4", edge="#0891b2", label="#0f172a",
        hero_top="#0891b2", hero_left="#0e7490", hero_right="#155e75", hero_label="#ffffff",
        good="#047857", bad="#b91c1c",
    ),
}

FONTS = """
  .sans { font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif; }
  .serif { font-family: Georgia, "Times New Roman", serif; }
  .mono { font-family: ui-monospace, SFMono-Regular, Consolas, Menlo, monospace; }
"""


def hexagon(cx, cy, r):
    return [(cx + r * math.cos(math.radians(a)), cy + r * 0.5 * math.sin(math.radians(a)))
            for a in range(0, 360, 60)]


def pts(points):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def prism(node, t, hero=False, label_size=None):
    """node = (x, y, radius, height, label); y is the base centre on the floor."""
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
    if label:
        size = label_size or (15 if hero else 11)
        out.append(f'<text x="{x}" y="{y - h + size * 0.35:.1f}" text-anchor="middle" font-size="{size}" '
                   f'font-weight="700" letter-spacing="1.2" fill="{c["label"]}" class="mono">{label}</text>')
    out.append("</g>")
    return "\n".join(out)


def svg(w, h, body, style="", label="", defs=""):
    """Wraps body in an <svg> with the shared fonts, a reduced-motion guard and an accessible label."""
    role = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" {role}>
<defs>{defs}</defs>
<style>{FONTS}{style}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>
{body}
</svg>
'''


def write_pair(name, build):
    """build(t) returns SVG text; writes <name>-dark.svg and <name>-light.svg next to this file."""
    for mode, t in THEMES.items():
        (OUT / f"{name}-{mode}.svg").write_text(build(t), encoding="utf-8")
