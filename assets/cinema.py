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
{shield}
{"".join(parts)}
<g class="redact mono">
  <rect x="{rx - rw / 2:.0f}" y="{ry - s["redact"] * 1.15:.0f}" width="{rw:.0f}" height="{s["redact"] * 1.6:.0f}" rx="8" fill="{t["bg1"]}" fill-opacity=".6" stroke="{t["accent"]}" stroke-opacity=".6"/>
  <text x="{rx}" y="{ry}" text-anchor="middle" font-size="{s["redact"]}" font-weight="700" fill="{t["accent"]}">[PII_REDACTED]</text>
</g>
<text x="{stx}" y="{sty}" text-anchor="middle" class="mono status" font-size="{s["status"]}" font-weight="700" letter-spacing="1.5" fill="{t["good"]}">● 577 TESTS PASS  ·  BLOCKED</text>'''
    style = f"""
  .shield {{ transform-box: fill-box; transform-origin: center; animation: shield {LOOP}s ease-out infinite; }}
  .spin {{ transform-box: fill-box; transform-origin: center; animation: spin 24s linear infinite; }}
  .flare {{ transform-box: fill-box; transform-origin: center; animation: flare {LOOP}s ease-out infinite; }}
  .flash {{ transform-box: fill-box; transform-origin: center; animation: flash {LOOP}s ease-out infinite; }}
  .beam {{ animation: beam {LOOP}s cubic-bezier(.6,0,.3,1) infinite; }}
  .label {{ animation: label {LOOP}s linear infinite; }}
  .redact {{ animation: redact {LOOP}s ease-out infinite; }}
  .status {{ animation: status {LOOP}s ease-in-out infinite; }}
  {kf("spin", [("to", "transform: rotate(360deg)")])}
  {kf("shield", [("0%, 19%", "transform: scale(1)"), ("22%", "transform: scale(1.06)"), ("32%, 100%", "transform: scale(1)")])}
  {kf("flare", [("0%, 19%", "opacity: 0"), ("21%", "opacity: .45"), ("34%, 100%", "opacity: 0")])}
  {kf("flash", [("0%, 19%", "opacity: 0; transform: scale(.3)"), ("21%", "opacity: 1; transform: scale(1)"), ("30%, 100%", "opacity: 0; transform: scale(2.4)")])}
  {kf("beam", [("0%, 4%", f"stroke-dashoffset: {length}; opacity: 1"), ("20%", "stroke-dashoffset: 0; opacity: 1"), ("30%, 100%", "stroke-dashoffset: 0; opacity: 0")])}
  {kf("label", [("0%, 3%", "opacity: 0"), ("8%, 26%", "opacity: 1"), ("32%, 100%", "opacity: 0")])}
  {kf("redact", [("0%, 54%", "opacity: 0; transform: translateY(6px)"), ("60%, 94%", "opacity: 1; transform: none"), ("100%", "opacity: 0")])}
  {kf("status", [("0%, 62%", "opacity: 0"), ("66%, 82%", "opacity: 1"), ("74%, 90%", "opacity: .55"), ("96%", "opacity: 1"), ("100%", "opacity: 0")])}
  {" ".join(frames)}
"""
    glows = (f'<filter id="glowr" filterUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"><feGaussianBlur stdDeviation="4" result="b"/>'
             f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
             f'<filter id="glowc" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="6" result="b"/>'
             f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    fade = dict(cx="62%", cy="52%", x1=0, y1=0, x2=1, y2=0)
    return svg(w, h, frame(w, h, t, grid(h, t) + body), style,
               "Animated scene: a prompt-injection beam hits ProofHire Shield, the personal data is redacted and the tests pass",
               defs(w, h, t, fade) + glows)


def flythrough(t):
    w, h = DESKTOP["w"], DESKTOP["h"]
    x, y, r = DESKTOP["hero"][0], DESKTOP["hero"][1] - 50, DESKTOP["hero"][2]
    rings, frames = [], []
    for i in range(6):
        a = 2 + i * 6
        frames.append(kf(f"r{i}", [
            (f"0%, {a}%", "transform: scale(.4); opacity: 0"),
            (f"{a + 4}%", "opacity: .8"),
            (f"{a + 16}%, 100%", "transform: scale(9); opacity: 0"),
        ]))
        rings.append(f'<polygon points="{pts(hexagon(x, y, r))}" fill="none" stroke="{t["accent"]}" stroke-width="1.5" '
                     f'opacity="0" style="transform-box: fill-box; transform-origin: center; animation: r{i} 12s ease-in infinite"/>')
    text = f'''<g class="sans title">
    <text x="62" y="150" font-size="60" font-weight="700" letter-spacing="-1.5" fill="{t["ink"]}">Bhanu Gupta</text>
    <text x="64" y="196" font-size="25" fill="{t["sub"]}">AI &amp; full-stack engineer who ships <tspan class="serif" font-style="italic" fill="{t["accent"]}">tested</tspan> software.</text>
  </g>'''
    style = STYLE + f"""
  .fly {{ transform-box: view-box; transform-origin: {x}px {y}px; animation: fly 12s cubic-bezier(.16,.8,.24,1) infinite; }}
  .title {{ animation: title 12s ease-out infinite; }}
  {kf("fly", [("0%", "transform: scale(7); opacity: 0"), ("6%", "opacity: 1"), ("45%, 95%", "transform: scale(1); opacity: 1"), ("100%", "transform: scale(1); opacity: 0")])}
  {kf("title", [("0%, 38%", "opacity: 0; transform: translateX(-12px)"), ("52%, 95%", "opacity: 1; transform: none"), ("100%", "opacity: 0")])}
  {" ".join(frames)}
"""
    fade = dict(cx="78%", cy="58%", x1=0, y1=0, x2=1, y2=0)
    inner = f'<g class="fly">{grid(h, t)}{scene(DESKTOP, t)}</g>{"".join(rings)}{text}'
    return svg(w, h, frame(w, h, t, inner), style,
               "Bhanu Gupta: the camera pulls back out of the AI stack to reveal the full network", defs(w, h, t, fade))


if __name__ == "__main__":
    for mode, t in THEMES.items():
        (OUT / f"intercept-{mode}.svg").write_text(intercept(t, mode, WIDE), encoding="utf-8")
        (OUT / f"intercept-mobile-{mode}.svg").write_text(intercept(t, mode, TALL), encoding="utf-8")
        (OUT / f"flythrough-{mode}.svg").write_text(flythrough(t), encoding="utf-8")
