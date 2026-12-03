"""Builds the threat radar, browser race, harbour strip and departures board. Run: python assets/hud.py"""
import json
import math
from datetime import datetime
from html import escape

from theme import OUT, svg, write_pair

STATS = json.loads((OUT / "stats.json").read_text(encoding="utf-8"))

# (code, name, defended by, angle in degrees, radius fraction)
THREATS = [
    ("LLM01", "Prompt Injection", "ProofHire · Prompt Defence", 20, .78),
    ("LLM02", "Sensitive Info Disclosure", "ProofHire PII redaction", 70, .55),
    ("LLM05", "Improper Output Handling", "", 115, .82),
    ("LLM06", "Excessive Agency", "", 160, .45),
    ("LLM07", "System Prompt Leakage", "Prompt Defence", 205, .7),
    ("AML.T0051", "LLM Prompt Injection", "Prompt Defence", 250, .88),
    ("AML.T0043", "Craft Adversarial Data", "Adversarial Transport AI", 295, .6),
    ("AML.T0015", "Evade ML Model", "Adversarial Transport AI", 340, .35),
]

FRAME = """
  .sweep { transform-box: view-box; animation: spin 6s linear infinite; }
  .blip { animation: blip 2.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
  .glitch { animation: glitch 4.5s steps(1) infinite; }
  @keyframes spin { to { transform: rotate(360deg); } }
  @keyframes blip { 0%,100% { opacity: 1; } 50% { opacity: .45; } }
  @keyframes glitch { 0%,88%,100% { transform: none; opacity: 1; } 90% { transform: translate(3px,-1px); opacity: .7; } 92% { transform: translate(-2px,1px); } 94% { transform: none; opacity: .85; } }
"""


def panel(w, h, t):
    return (f'<rect width="{w}" height="{h}" rx="16" fill="url(#bg)"/>'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16" fill="none" stroke="{t["edge"]}" stroke-opacity=".25"/>')


def bg(t):
    return (f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg1"]}"/>'
            f'<stop offset="1" stop-color="{t["bg2"]}"/></linearGradient>')


def scope(t, cx, cy, r, label_size):
    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r * f:.0f}" fill="none" stroke="{t["edge"]}" stroke-opacity=".25"/>'
                    for f in (.33, .66, 1))
    axes = f'<line x1="{cx - r}" y1="{cy}" x2="{cx + r}" y2="{cy}"/><line x1="{cx}" y1="{cy - r}" x2="{cx}" y2="{cy + r}"/>'
    sweep = (f'<g class="sweep" style="transform-origin: {cx}px {cy}px">'
             f'<path d="M{cx},{cy} L{cx + r},{cy} A{r},{r} 0 0 0 {cx + r * math.cos(math.radians(-40)):.1f},'
             f'{cy + r * math.sin(math.radians(-40)):.1f} Z" fill="url(#sweepg)"/></g>')
    blips = []
    for i, (code, _, by, ang, f) in enumerate(THREATS):
        x, y = cx + r * f * math.cos(math.radians(ang)), cy + r * f * math.sin(math.radians(ang))
        on = bool(by)
        colour, op = (t["accent"], 1) if on else (t["muted"], .45)
        halo = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="11" fill="{colour}" opacity=".18"/>' if on else ""
        blips.append(f'<g class="{"blip" if on else ""}" style="animation-delay:{-i * .3:.1f}s" opacity="{op}">{halo}'
                     f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{colour}"/>'
                     f'<text x="{x + 10:.1f}" y="{y - 8:.1f}" class="mono" font-size="{label_size}" fill="{colour}">{code}</text></g>')
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{t["bg1"]}" fill-opacity=".55"/>{rings}'
            f'<g stroke="{t["edge"]}" stroke-opacity=".18">{axes}</g>{sweep}{"".join(blips)}')


def radar_defs(t):
    return bg(t) + (f'<radialGradient id="sweepg" cx="0" cy="0" r="1"><stop offset="0" stop-color="{t["accent"]}" stop-opacity=".5"/>'
                    f'<stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/></radialGradient>')


def threat_rows(t, x, y, step, size, wide):
    out = []
    for i, (code, name, by, _, _) in enumerate(THREATS):
        on = bool(by)
        c = t["accent"] if on else t["muted"]
        right = by if wide and on else ("DEFENDED" if on else "MONITORED")
        out.append(f'<text x="{x}" y="{y + i * step}" class="mono" font-size="{size}" fill="{c}" opacity="{1 if on else .6}">'
                   f'{escape(code)}<tspan fill="{t["ink"] if on else t["muted"]}" class="sans"> {escape(name)}</tspan>'
                   f'<tspan fill="{c}"> · {escape(right)}</tspan></text>')
    return "".join(out)


