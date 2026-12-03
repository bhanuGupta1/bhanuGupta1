"""Builds intercept-*.svg (prompt-injection intercept loop) and flythrough-*.svg (banner pull-back). Run: python assets/cinema.py"""
import math
import random

from banner import DESKTOP, STYLE, defs, frame, grid, scene
from theme import OUT, THEMES, hexagon, prism, pts, svg

BEAM_RED = {"dark": "#f87171", "light": "#b91c1c"}
LOOP = 10

# Impact point, shield, prism and text anchors per layout.
WIDE = dict(w=1200, h=360, beam=(60, 590, 180), shield=(670, 180, 96), prism=(850, 300, 54, 40),
            redact=(330, 270), status=(330, 325), eyebrow=(60, 60), label=(70, 150),
            sizes=dict(label=18, redact=28, status=20, eyebrow=18, prism=14))
TALL = dict(w=600, h=520, beam=(30, 300, 240), shield=(370, 240, 74), prism=(480, 330, 48, 34),
            redact=(300, 420), status=(300, 480), eyebrow=(30, 64), label=(30, 140),
            sizes=dict(label=22, redact=30, status=22, eyebrow=22, prism=14))


def upright(cx, cy, r):
    return [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(30, 390, 60)]


def kf(name, stops):
    return f"@keyframes {name} {{ " + " ".join(f"{k} {{ {v} }}" for k, v in stops) + " }"


def intercept(t, mode, L):
    w, h, s = L["w"], L["h"], L["sizes"]
    x0, ix, by = L["beam"]
    sx, sy, sr = L["shield"]
    red = BEAM_RED[mode]
    length = ix - x0
    rng = random.Random(4)
    rx, ry = L["redact"]
    span = s["redact"] * 0.62 * len("[PII_REDACTED]")
    parts, frames = [], []
    for i in range(14):
        sdx, sdy = rng.uniform(-170, 40), rng.uniform(-90, 90)
        tdx = rx - span / 2 + span * i / 13 - ix
        tdy = ry - s["redact"] * 0.35 - by
        frames.append(kf(f"p{i}", [
            ("0%, 21%", "transform: translate(0, 0); opacity: 0"),
            ("23%", "opacity: 1"),
            ("38%", f"transform: translate({sdx:.0f}px, {sdy:.0f}px); opacity: 1"),
            ("55%", f"transform: translate({tdx:.0f}px, {tdy:.0f}px); opacity: .9"),
            ("62%, 100%", f"transform: translate({tdx:.0f}px, {tdy:.0f}px); opacity: 0"),
        ]))
        parts.append(f'<circle cx="{ix}" cy="{by}" r="{rng.uniform(2, 3.6):.1f}" fill="{t["accent"]}" opacity="0" '
                     f'style="animation: p{i} {LOOP}s ease-in-out infinite"/>')
    px, py, pr, ph = L["prism"]
    floor = "".join(f'<polygon points="{pts(hexagon(sx, sy + sr * 0.95, sr * k))}" fill="none" stroke="{t["edge"]}" '
                    f'stroke-opacity="{0.5 - k * 0.25:.2f}"/>' for k in (0.6, 1.0, 1.4))
    shield = (f'<g class="shield">'
              f'<polygon points="{pts(upright(sx, sy, sr))}" fill="{t["glow"]}" fill-opacity=".1" stroke="{t["accent"]}" stroke-width="2.5" filter="url(#glowc)"/>'
              f'<polygon points="{pts(upright(sx, sy, sr * 0.74))}" fill="none" stroke="{t["accent"]}" stroke-opacity=".55" stroke-dasharray="6 8" class="spin"/>'
              f'<polygon points="{pts(upright(sx, sy, sr * 0.48))}" fill="none" stroke="{t["accent"]}" stroke-opacity=".35"/>'
              f'<polygon points="{pts(upright(sx, sy, sr))}" fill="{t["accent"]}" opacity="0" class="flare"/></g>')
    beam = (f'<path d="M{x0},{by} H{ix}" stroke="{red}" stroke-width="4" stroke-linecap="round" filter="url(#glowr)" '
            f'stroke-dasharray="{length}" opacity=".3" class="beam"/>'
            f'<circle cx="{ix}" cy="{by}" r="26" fill="{red}" opacity="0" class="flash" filter="url(#glowr)"/>')
    lx, ly = L["label"]
    ex, ey = L["eyebrow"]
    stx, sty = L["status"]
    rw = span + 36
    body = f'''<g class="mono">
  <text x="{ex}" y="{ey}" font-size="{s["eyebrow"]}" letter-spacing="2" fill="{t["muted"]}">LIVE INTERCEPT  ·  OWASP LLM01</text>
  <text x="{lx}" y="{ly}" font-size="{s["label"]}" fill="{red}" opacity=".5" class="label">&gt; ignore previous instructions…</text>
</g>
{floor}
{beam}
{prism((px, py, pr, ph, "PROOFHIRE"), t, hero=True, label_size=s["prism"])}
