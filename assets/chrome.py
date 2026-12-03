"""Builds dividers, section headers, the footer and contact pills. Run: python assets/chrome.py"""
import xml.etree.ElementTree as ET

from theme import OUT, hexagon, prism, pts, svg, write_pair

HEADS = {
    "featured": ("01", "FEATURED WORK"),
    "experience": ("02", "EXPERIENCE"),
    "projects": ("03", "MORE PROJECTS"),
    "stack": ("04", "TECH STACK"),
    "certs": ("05", "CERTIFICATIONS"),
    "activity": ("06", "ACTIVITY"),
}
PILLS = {"email": "EMAIL", "linkedin": "LINKEDIN", "medium": "MEDIUM", "hackthebox": "HACK THE BOX", "cv": "CV"}


def divider(t):
    defs = f'''<linearGradient id="line" x1="0" x2="1"><stop offset="0" stop-color="{t["edge"]}" stop-opacity="0"/><stop offset=".5" stop-color="{t["edge"]}" stop-opacity=".7"/><stop offset="1" stop-color="{t["edge"]}" stop-opacity="0"/></linearGradient>
<filter id="glow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="2.5"/></filter>'''
    body = f'''<rect x="40" y="13.5" width="1120" height="1" fill="url(#line)"/>
<g class="spark"><circle cx="0" cy="14" r="5" fill="{t["accent"]}" opacity=".6" filter="url(#glow)"/><circle cx="0" cy="14" r="1.8" fill="{t["accent"]}"/></g>
<polygon points="{pts(hexagon(600, 14, 11))}" fill="{t["bg1"]}" stroke="{t["edge"]}" stroke-width="1.4"/>
<polygon points="{pts(hexagon(600, 14, 4))}" fill="{t["accent"]}"/>'''
    style = """
  .spark { animation: glide 6s linear infinite; }
  @keyframes glide { 0% { transform: translateX(60px); opacity: 0; } 10%, 90% { opacity: 1; } 100% { transform: translateX(1140px); opacity: 0; } }"""
    return svg(1200, 28, body, style, defs=defs)


def head(index, title):
    def build(t):
        end = min(1190, 120 + len(title) * 34 * 0.68 + 28)
        defs = (f'<linearGradient id="taper" x1="0" x2="1"><stop offset="0" stop-color="{t["accent"]}"/>'
                f'<stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/></linearGradient>')
        body = f'''{prism((22, 38, 13, 9, ""), t, hero=True)}
<text x="48" y="40" class="mono" font-size="18" font-weight="700" letter-spacing="1.5" fill="{t["accent"]}">{index} //</text>
<text x="120" y="41" class="sans" font-size="34" font-weight="700" letter-spacing="-.3" fill="{t["ink"]}">{title}</text>
<polygon points="{end:.0f},28 1190,30 1190,31 {end:.0f},34" fill="url(#taper)"/>'''
        return svg(1200, 56, body, label=title.title(), defs=defs)
    return build


def footer(t):
    w, h, hy, vx = 1200, 150, 64, 600
    rays = "".join(f'<line x1="{vx}" y1="{hy}" x2="{vx + i * 140}" y2="{h}"/>' for i in range(-12, 13))
    rows = "".join(f'<line x1="0" y1="{hy + (h - hy) * (k / 7) ** 2:.1f}" x2="{w}" y2="{hy + (h - hy) * (k / 7) ** 2:.1f}"/>'
                   for k in range(1, 8))
    defs = f'''<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg1"]}"/><stop offset="1" stop-color="{t["bg2"]}"/></linearGradient>
<radialGradient id="glow" cx="50%" cy="{hy / h:.2f}" r="45%"><stop offset="0" stop-color="{t["glow"]}" stop-opacity=".35"/><stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/></radialGradient>
<linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["accent"]}" stop-opacity="0"/><stop offset="1" stop-color="{t["accent"]}" stop-opacity=".18"/></linearGradient>
<clipPath id="card"><rect width="{w}" height="{h}" rx="16"/></clipPath>'''
    body = f'''<g clip-path="url(#card)">
  <rect width="{w}" height="{h}" fill="url(#bg)"/>
  <rect width="{w}" height="{h}" fill="url(#glow)"/>
