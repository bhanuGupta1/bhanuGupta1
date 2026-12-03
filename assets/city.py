"""Builds city-dark.svg and city-light.svg, one tower per day, from stats.json. Run: python assets/city.py"""
import json
import math

from theme import OUT, THEMES, pts, svg

W, H = 1200, 420
WEEKS, DAYS = 52, 7
OX, OY = 110, 185
AX, AY = 19, 3     # one week step on screen
BX, BY = -10, 8    # one weekday step on screen
MAX_H = 95
RAMPS = {
    "dark": ["#13203E", "#0E4A6F", "#087EA4", "#06B6D4", "#22D3EE"],
    "light": ["#E2E8F0", "#BAE6FD", "#38BDF8", "#0284C7", "#0369A1"],
}


def shade(hex_colour, f):
    r, g, b = (int(hex_colour[i:i + 2], 16) for i in (1, 3, 5))
    return f"#{int(r * f):02x}{int(g * f):02x}{int(b * f):02x}"


def at(w, d):
    return OX + w * AX + d * BX, OY + w * AY + d * BY


def tower(w, d, count, peak, ramp):
    inset = 0.14
    corners = [at(w + a, d + b) for a, b in ((inset, inset), (1 - inset, inset), (1 - inset, 1 - inset), (inset, 1 - inset))]
    level = 0 if count == 0 else 1 + min(3, int(4 * math.log1p(count) / math.log1p(peak)))
    h = 0 if count == 0 else 6 + (MAX_H - 6) * math.log1p(count) / math.log1p(peak)
    top = [(x, y - h) for x, y in corners]
    colour = ramp[level]
    if not h:
        return f'<polygon points="{pts(top)}" fill="{colour}" opacity=".7"/>'
    right = [corners[1], corners[2], top[2], top[1]]
    front = [corners[3], corners[2], top[2], top[3]]
    return (f'<g class="rise" style="animation-delay:{0.012 * (w * DAYS + d):.2f}s">'
            f'<polygon points="{pts(front)}" fill="{shade(colour, .62)}"/>'
            f'<polygon points="{pts(right)}" fill="{shade(colour, .8)}"/>'
            f'<polygon points="{pts(top)}" fill="{colour}"/></g>')


def skyline(t):
    base = 172
    blocks = [(640, 26, 30), (672, 18, 44), (696, 30, 24), (760, 22, 52), (786, 34, 36), (824, 16, 60),
              (846, 28, 40), (930, 24, 48), (958, 36, 30), (1000, 20, 56), (1024, 30, 34), (1060, 26, 22)]
    shapes = "".join(f'<rect x="{x}" y="{base - h}" width="{w}" height="{h}"/>' for x, w, h in blocks)
    # Sky Tower: shaft, pod, needle.
    shapes += (f'<rect x="895" y="{base - 112}" width="8" height="112"/>'
               f'<rect x="886" y="{base - 122}" width="26" height="12" rx="4"/>'
               f'<rect x="898" y="{base - 158}" width="2.5" height="38"/>')
    water = "".join(f'<line x1="{x}" y1="{base + 6 + 5 * i}" x2="{x + 60 - 10 * i}" y2="{base + 6 + 5 * i}"/>'
                    for i in range(3) for x in range(600 + 23 * i, 1120, 95))
    return (f'<g fill="{t["muted"]}" opacity=".28">{shapes}</g>'
            f'<line x1="560" y1="{base}" x2="1160" y2="{base}" stroke="{t["edge"]}" stroke-opacity=".35"/>'
            f'<g stroke="{t["edge"]}" stroke-opacity=".22" stroke-width="1.5">{water}</g>')


def build(t, mode, stats):
    days = [d["count"] for d in stats["daily"]][-WEEKS * DAYS:]
    peak = max(max(days), 1)
    towers = "".join(tower(i // DAYS, i % DAYS, c, peak, RAMPS[mode])
                     for i, c in sorted(enumerate(days), key=lambda e: (e[0] % DAYS, e[0] // DAYS)))
    ground = [at(0, 0), at(WEEKS, 0), at(WEEKS, DAYS), at(0, DAYS)]
    body = f'''<rect width="{W}" height="{H}" rx="16" fill="{t["bg1"]}"/>
<rect width="{W}" height="{H}" rx="16" fill="url(#sky)"/>
{skyline(t)}
<polygon points="{pts([(x, y + 4) for x, y in ground])}" fill="{t["bg2"]}" stroke="{t["edge"]}" stroke-opacity=".3"/>
{towers}
<text x="44" y="62" class="sans" font-size="28" font-weight="700" fill="{t["ink"]}">{stats["contributions_year"]:,} contributions in the last year</text>
<text x="44" y="94" class="mono" font-size="16" letter-spacing="1.2" fill="{t["muted"]}">ONE TOWER PER DAY · AUCKLAND</text>'''
    defs = (f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["glow"]}" stop-opacity=".12"/>'
            f'<stop offset=".5" stop-color="{t["glow"]}" stop-opacity="0"/></linearGradient>')
    style = """
  .rise { animation: rise .7s cubic-bezier(.2,.8,.2,1) both; }
  @keyframes rise { from { transform: translateY(24px); } to { transform: none; } }
"""
    return svg(W, H, body, style=style, defs=defs,
               label=f'Isometric city of {stats["contributions_year"]} GitHub contributions in the last year, one tower per day')


if __name__ == "__main__":
    stats = json.loads((OUT / "stats.json").read_text(encoding="utf-8"))
    for mode, t in THEMES.items():
        (OUT / f"city-{mode}.svg").write_text(build(t, mode, stats), encoding="utf-8")
