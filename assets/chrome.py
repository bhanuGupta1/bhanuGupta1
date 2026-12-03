"""Builds dividers, section headers, the footer and contact pills. Run: python assets/chrome.py"""
import xml.etree.ElementTree as ET

from theme import OUT, hexagon, prism, pts, svg, write_pair

HEADS = {
    "featured": ("01", "FEATURED WORK"),
    "experience": ("02", "EXPERIENCE"),
    "projects": ("03", "MORE PROJECTS"),
    "lab": ("04", "SECURITY LAB"),
    "stack": ("05", "TECH STACK"),
    "certs": ("06", "CERTIFICATIONS"),
    "activity": ("07", "ACTIVITY"),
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
  <g stroke="{t["grid"]}" stroke-opacity="{t["grid_op"] * 2.5:.2f}" stroke-width="1">{rays}{rows}</g>
  <line x1="0" y1="{hy}" x2="{w}" y2="{hy}" stroke="{t["edge"]}" stroke-opacity=".6"/>
  <rect class="scan" y="{hy}" width="{w}" height="18" fill="url(#scan)"/>
  <text x="{vx}" y="44" text-anchor="middle" class="mono" font-size="26" font-weight="700" letter-spacing="3" fill="{t["ink"]}">BUILT IN AUCKLAND, NZ  <tspan fill="{t["accent"]}">·</tspan>  BACK TO TOP ↑</text>
</g>'''
    style = f"""
  .scan {{ animation: scan 5s linear infinite; }}
  @keyframes scan {{ 0% {{ transform: translateY(-18px); opacity: 0; }} 15% {{ opacity: 1; }} 100% {{ transform: translateY({h - hy}px); opacity: 0; }} }}"""
    return svg(w, h, body, style, label="Built in Auckland, NZ. Back to top", defs=defs)


def glyph(name, t):
    c = t["accent"]
    stroke = f'fill="none" stroke="{c}" stroke-width="1.6" stroke-linejoin="round"'
    if name == "email":
        return f'<rect x="14" y="16" width="18" height="13" rx="2" {stroke}/><polyline points="14,17 23,24 32,17" {stroke}/>'
    if name == "linkedin":
        return (f'<rect x="14" y="13" width="18" height="18" rx="3" fill="{c}"/>'
                f'<text x="23" y="27" text-anchor="middle" class="sans" font-size="12" font-weight="700" fill="{t["top"]}">in</text>')
    if name == "medium":
        return f'<text x="23" y="29" text-anchor="middle" class="serif" font-size="20" font-weight="700" fill="{c}">M</text>'
    if name == "hackthebox":
        return (f'<polygon points="{pts([(23, 12), (32, 17), (32, 27), (23, 32), (14, 27), (14, 17)])}" {stroke}/>'
                f'<polyline points="14,17 23,22 32,17" {stroke}/><line x1="23" y1="22" x2="23" y2="32" {stroke}/>')
    return (f'<path d="M16 12 h10 l6 6 v14 h-16 z" {stroke}/><polyline points="26,12 26,18 32,18" {stroke}/>'
            f'<line x1="19" y1="23" x2="29" y2="23" {stroke}/><line x1="19" y1="27" x2="26" y2="27" {stroke}/>')


def pill(name, label):
    w = 120 if name == "cv" else 200

    def build(t):
        dot = (f'<circle class="dot" cx="{w - 18}" cy="22" r="4" fill="{t["accent"]}"/>' if name == "email" else "")
        body = f'''<rect x=".5" y=".5" width="{w - 1}" height="43" rx="21.5" fill="{t["top"]}" stroke="{t["edge"]}" stroke-opacity=".7"/>
{glyph(name, t)}
<text x="44" y="27" class="mono" font-size="14" font-weight="700" letter-spacing="1.5" fill="{t["ink"]}">{label}</text>
{dot}'''
        style = """
  .dot { animation: pulse 2.4s ease-in-out infinite; transform-origin: center; transform-box: fill-box; }
  @keyframes pulse { 0%, 100% { opacity: .35; transform: scale(.8); } 50% { opacity: 1; transform: scale(1.15); } }"""
        return svg(w, 44, body, style, label=label.title())
    return build


write_pair("divider", divider)
write_pair("footer", footer)
for slug, (index, title) in HEADS.items():
    write_pair(f"head-{slug}", head(index, title))
for name, label in PILLS.items():
    write_pair(f"pill-{name}", pill(name, label))

for f in OUT.glob("*.svg"):
    ET.parse(f)
