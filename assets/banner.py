"""Builds banner-{dark,light}.svg and banner-mobile-{dark,light}.svg. Run: python assets/banner.py"""
import json
from datetime import datetime, timedelta, timezone

from theme import OUT, THEMES, prism, svg

STATS = OUT / "stats.json"
# shortcut: fixed NZDT offset, so the date can be off by an hour outside daylight saving; use zoneinfo if that matters.
AKL = timezone(timedelta(hours=13))

# (x, y, radius, height, label); y is the base centre on the floor.
DESKTOP = dict(
    w=1200, h=320,
    nodes=[(725, 252, 40, 30, "TESTS"), (850, 292, 40, 24, "CLOUD"), (1088, 270, 40, 34, "API"),
           (1112, 158, 54, 26, "SECURITY"), (788, 140, 38, 22, "DATA")],
    hero=(955, 222, 58, 30, "AI"),
    links=[(0, 5), (1, 5), (2, 5), (3, 5), (4, 5), (0, 1), (3, 2)],
)
MOBILE = dict(
    w=600, h=560,
    nodes=[(120, 470, 46, 30, "TESTS"), (245, 520, 46, 24, "CLOUD"), (470, 492, 46, 34, "API"),
           (480, 372, 62, 26, "SECURITY"), (150, 352, 44, 22, "DATA")],
    hero=(310, 440, 64, 30, "AI"),
    links=[(0, 5), (1, 5), (2, 5), (3, 5), (4, 5), (0, 1), (3, 2)],
    label=16,
)
LAYERS, GAP = 3, 14


def readout():
    """Live line from stats.json written by the daily workflow; absent locally until it runs."""
    if not STATS.exists():
        return ""
    s = json.loads(STATS.read_text(encoding="utf-8"))
    line = f'AKL  ·  {s["contributions_year"]:,} CONTRIBS'
    if s["last_push"]:
        # A date, not "N hours ago": the image is only rebuilt once a day.
        pushed = datetime.fromisoformat(s["last_push"].replace("Z", "+00:00")).astimezone(AKL)
        line += f"  ·  LAST PUSH {pushed:%d %b}".upper()
    return line


def scene(L, t):
    nodes = L["nodes"] + [L["hero"]]
    centre = [(n[0], n[1] - n[3] / 2) for n in nodes]
    paths = [f"M{centre[a][0]:.0f},{centre[a][1]:.0f} L{centre[b][0]:.0f},{centre[b][1]:.0f}" for a, b in L["links"]]
    links = "".join(f'<path d="{d}"/>' for d in paths)
    # Packets ride the links toward the AI stack; staggered so they never move in lockstep.
    packets = "".join(
        f'<circle r="3.2" class="packet" style="offset-path: path(\'{d}\'); animation-delay: {-i * 0.7:.1f}s"/>'
        for i, d in enumerate(paths))
    x, y, r, h, label = L["hero"]
    stack = [prism((x, y - i * (h + GAP), r, h, label if i == LAYERS - 1 else ""), t, i == LAYERS - 1)
             for i in range(LAYERS)]
    parts = []
    for i, n in sorted(enumerate(nodes), key=lambda p: p[1][1]):
        if n is L["hero"]:
            parts.append('<g class="hero">' + "\n".join(stack) + "</g>")
        else:
            parts.append(f'<g class="breathe" style="animation-delay: {-i * 1.1:.1f}s">{prism(n, t, label_size=L.get("label"))}</g>')
    return (f'<g class="pulse" stroke="{t["edge"]}" stroke-width="1.2" stroke-dasharray="3 5" fill="none">{links}</g>'
            f'<g fill="{t["accent"]}" filter="url(#spark)">{packets}</g>'
            f'<g filter="url(#lift)">{"".join(parts)}</g>')


def grid(h, t):
    lines = []
    for i in range(-20, 40):
        x0 = i * 44 - h
        lines.append(f'<line x1="{x0}" y1="{h}" x2="{x0 + 2 * h}" y2="0"/>')
        lines.append(f'<line x1="{x0}" y1="0" x2="{x0 + 2 * h}" y2="{h}"/>')
    return (f'<g stroke="{t["grid"]}" stroke-opacity="{t["grid_op"]}" stroke-width="1" '
            f'mask="url(#fade)">{"".join(lines)}</g>')


STYLE = """
  .hero { animation: float 7s ease-in-out infinite; }
  .breathe { animation: breathe 5.5s ease-in-out infinite; }
  .pulse { animation: pulse 3.5s ease-in-out infinite; }
  .packet { offset-rotate: 0deg; animation: travel 3.2s linear infinite; }
  .ping { transform-origin: center; transform-box: fill-box; animation: ping 2.6s ease-out infinite; }
  @keyframes float { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-7px); } }
  @keyframes breathe { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-3px); } }
  @keyframes pulse { 0%,100% { stroke-opacity: .25; } 50% { stroke-opacity: .7; } }
  @keyframes travel { 0% { offset-distance: 0%; opacity: 0; } 15% { opacity: 1; } 85% { opacity: 1; } 100% { offset-distance: 100%; opacity: 0; } }
  @keyframes ping { 0% { transform: scale(1); opacity: .8; } 100% { transform: scale(3.2); opacity: 0; } }
"""


def defs(w, h, t, fade):
    return f'''
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg1"]}"/><stop offset="1" stop-color="{t["bg2"]}"/></linearGradient>
  <radialGradient id="glow" cx="{fade["cx"]}" cy="{fade["cy"]}" r="45%"><stop offset="0" stop-color="{t["glow"]}" stop-opacity=".22"/><stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/></radialGradient>
  <linearGradient id="fadeg" x1="{fade["x1"]}" y1="{fade["y1"]}" x2="{fade["x2"]}" y2="{fade["y2"]}"><stop offset=".38" stop-color="#fff" stop-opacity="0"/><stop offset=".62" stop-color="#fff"/></linearGradient>
  <mask id="fade"><rect width="{w}" height="{h}" fill="url(#fadeg)"/></mask>
  <filter id="lift" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="10" stdDeviation="9" flood-color="#000" flood-opacity=".35"/></filter>
  <filter id="spark" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="card"><rect width="{w}" height="{h}" rx="16"/></clipPath>'''


def frame(w, h, t, inner):
    return (f'<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="url(#bg)"/>'
            f'<rect width="{w}" height="{h}" fill="url(#glow)"/>{inner}</g>'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="none" stroke="{t["edge"]}" stroke-opacity=".22"/>')


LABEL = "Bhanu Gupta, AI and full-stack engineer who ships tested software, Auckland"


def desktop(t):
    L, live = DESKTOP, readout()
    w, h = L["w"], L["h"]
    text = f'''<g class="sans">
    <circle cx="66" cy="78" r="3.5" fill="{t["accent"]}" class="ping"/><circle cx="66" cy="78" r="3.5" fill="{t["accent"]}"/>
    <text x="80" y="83" class="mono" font-size="14" letter-spacing="2.2" fill="{t["muted"]}">AUCKLAND, NZ  ·  BIT GRADUATE, DEC 2026</text>
    <text x="62" y="150" font-size="60" font-weight="700" letter-spacing="-1.5" fill="{t["ink"]}">Bhanu Gupta</text>
    <text x="64" y="196" font-size="25" fill="{t["sub"]}">AI &amp; full-stack engineer who ships <tspan class="serif" font-style="italic" fill="{t["accent"]}">tested</tspan> software.</text>
    <text x="64" y="250" class="mono" font-size="14" letter-spacing="1.2" fill="{t["muted"]}">TEST AUTOMATION  ·  APPLIED AI  ·  LLM SECURITY  ·  CLOUD</text>
    <text x="64" y="292" class="mono" font-size="12" letter-spacing="1.6" fill="{t["accent"]}">{live}</text>
  </g>'''
    fade = dict(cx="78%", cy="58%", x1=0, y1=0, x2=1, y2=0)
    inner = grid(h, t) + scene(L, t) + text
    return svg(w, h, frame(w, h, t, inner), STYLE, LABEL, defs(w, h, t, fade))


def mobile(t):
    L, live = MOBILE, readout()
    w, h = L["w"], L["h"]
    text = f'''<g class="sans">
    <circle cx="44" cy="62" r="5" fill="{t["accent"]}" class="ping"/><circle cx="44" cy="62" r="5" fill="{t["accent"]}"/>
    <text x="62" y="69" class="mono" font-size="20" letter-spacing="2" fill="{t["muted"]}">AUCKLAND, NZ · DEC 2026</text>
    <text x="38" y="146" font-size="72" font-weight="700" letter-spacing="-2" fill="{t["ink"]}">Bhanu Gupta</text>
    <text x="40" y="196" font-size="30" fill="{t["sub"]}">AI &amp; full-stack engineer who</text>
    <text x="40" y="236" font-size="30" fill="{t["sub"]}">ships <tspan class="serif" font-style="italic" fill="{t["accent"]}">tested</tspan> software.</text>
    <text x="40" y="282" class="mono" font-size="17" letter-spacing="1" fill="{t["accent"]}">{live}</text>
  </g>'''
    fade = dict(cx="50%", cy="80%", x1=0, y1=0, x2=0, y2=1)
    inner = grid(h, t) + scene(L, t) + text
    return svg(w, h, frame(w, h, t, inner), STYLE, LABEL, defs(w, h, t, fade))


if __name__ == "__main__":
    for mode, t in THEMES.items():
        (OUT / f"banner-{mode}.svg").write_text(desktop(t), encoding="utf-8")
        (OUT / f"banner-mobile-{mode}.svg").write_text(mobile(t), encoding="utf-8")
