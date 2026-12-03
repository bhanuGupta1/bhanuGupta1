"""Builds the honeycomb tech stack and certificate cards. Run: python assets/panels.py"""
import textwrap
import xml.etree.ElementTree as ET

from theme import OUT, THEMES, prism, svg, write_pair

STACK = [
    ("LANGUAGES", ["Python", "TypeScript", "JavaScript", "Java", "SQL"]),
    ("AI & ML", ["Claude API", "AWS Bedrock", "PyTorch", "XGBoost", "SHAP", "Hugging Face"]),
    ("LLM SECURITY", ["OWASP LLM Top 10", "MITRE ATLAS", "Adversarial ML"]),
    ("BACKEND", ["FastAPI", "Node.js", "GraphQL", "Spring Boot", "PostgreSQL"]),
    ("FRONTEND & TESTING", ["React", "Next.js", "Tailwind", "Streamlit", "Playwright", "Cypress", "pytest", "Postman"]),
    ("CLOUD", ["AWS", "Terraform", "Docker", "GitHub Actions", "Cloudflare"]),
]

CERTS = [
    ("mcp", "A", "Introduction to Model Context Protocol", "ANTHROPIC", True),
    ("claude-api", "A", "Building with the Claude API", "ANTHROPIC", True),
    ("aws-genai", "AWS", "AWS Academy Generative AI Foundations", "AWS ACADEMY", True),
    ("aws-cloud", "AWS", "AWS Academy Cloud Foundations", "AWS ACADEMY", True),
    ("postman", "PM", "Postman API Fundamentals Student Expert", "POSTMAN", True),
    ("isc2-cc", "ISC²", "(ISC)² Certified in Cybersecurity", "IN PROGRESS", False),
    ("security-plus", "CT", "CompTIA Security+", "IN PROGRESS", False),
]

PULSE = """
  .isle { animation: pulse 4.5s ease-in-out infinite; }
  @keyframes pulse { 0%,100% { opacity: .82; } 50% { opacity: 1; } }
"""


def esc(s):
    return s.replace("&", "&amp;")


def chips(tools, x, y, width, size, t):
    """Lays tools out as wrapped mono chips; returns (svg, bottom y)."""
    out, cx, cy, h = [], x, y, size + 14
    for tool in tools:
        w = len(tool) * size * 0.6 + 22  # shortcut: monospace width estimate, fine for these short labels
        if cx + w > x + width and cx > x:
            cx, cy = x, cy + h + 8
        out.append(f'<rect x="{cx:.0f}" y="{cy}" width="{w:.0f}" height="{h}" rx="{h // 2}" fill="{t["top"]}" '
                   f'stroke="{t["edge"]}" stroke-opacity=".45"/>'
                   f'<text x="{cx + w / 2:.0f}" y="{cy + h / 2 + size * 0.35:.0f}" text-anchor="middle" '
                   f'font-size="{size}" fill="{t["ink"]}" class="mono">{esc(tool)}</text>')
        cx += w + 8
    return "".join(out), cy + h


def island(i, name, tools, x, y, width, title_size, chip_size, t):
    hexes = prism((x + 50, y + 70, 40, 26, f"{i + 1:02d}"), t, hero=i == 0, label_size=18)
    body, bottom = chips(tools, x + 110, y + 40, width - 120, chip_size, t)
    return (f'<g class="isle" style="animation-delay:-{i * 0.75}s">{hexes}</g>'
            f'<text x="{x + 110}" y="{y + 26}" font-size="{title_size}" font-weight="700" letter-spacing="1.5" '
            f'fill="{t["accent"]}" class="mono">{esc(name)}</text>{body}'), bottom


def frame(w, h, t, inner):
    defs = (f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg1"]}"/>'
            f'<stop offset="1" stop-color="{t["bg2"]}"/></linearGradient>'
            f'<radialGradient id="glow" cx="20%" cy="30%" r="60%"><stop offset="0" stop-color="{t["glow"]}" '
            f'stop-opacity=".14"/><stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/></radialGradient>')
    body = (f'<rect width="{w}" height="{h}" rx="16" fill="url(#bg)"/>'
            f'<rect width="{w}" height="{h}" rx="16" fill="url(#glow)"/>{inner}')
    return svg(w, h, body, PULSE, "Tech stack grouped into six areas", defs)


def stack(t):
    parts = []
    for i, (name, tools) in enumerate(STACK):
        x, y = 24 + (i % 3) * 392, 28 + (i // 3) * 230 + (i % 3 == 1) * 18
        parts.append(island(i, name, tools, x, y, 380, 18, 18, t)[0])
    return frame(1200, 500, t, "".join(parts))


def stack_mobile(t):
    parts, y = [], 24
    for i, (name, tools) in enumerate(STACK):
        part, bottom = island(i, name, tools, 16, y, 568, 22, 20, t)
        parts.append(part)
        y = max(bottom, y + 120) + 28
    return frame(600, y, t, "".join(parts))


def cert(issuer_mark, title, issuer, done):
    def build(t):
        lines = textwrap.wrap(title, 26)
        dash = "" if done else ' stroke-dasharray="6 6"'
        fill = "url(#metal)" if done else "none"
        defs = (f'<linearGradient id="metal" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg2"]}"/>'
                f'<stop offset=".5" stop-color="{t["top"]}"/><stop offset="1" stop-color="{t["bg1"]}"/></linearGradient>'
                '<linearGradient id="sheen" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                '<stop offset=".5" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
                '</linearGradient><clipPath id="c"><rect x="1" y="1" width="378" height="118" rx="12"/></clipPath>')
        style = ("\n  .sheen { animation: sheen 7s ease-in-out infinite; }"
                 "\n  @keyframes sheen { 0%,60% { transform: translateX(-160px); } 100% { transform: translateX(520px); } }")
        a = t["accent"]
        brackets = "".join(f'<path d="{d}" stroke="{a}" stroke-width="2.5" fill="none"/>' for d in (
            "M8 26V8H26", "M354 8H372V26", "M372 94V112H354", "M26 112H8V94"))
        text = "".join(f'<text x="98" y="{44 + n * 22}" font-size="17" font-weight="600" fill="{t["ink"]}" '
                       f'class="sans">{esc(line)}</text>' for n, line in enumerate(lines))
        seal = (f'<circle cx="346" cy="40" r="15" fill="{a}"/><path d="M339 40l5 5 9-10" stroke="{t["bg1"]}" '
                f'stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>') if done else ""
        sheen = '<rect class="sheen" x="0" y="-40" width="120" height="200" fill="url(#sheen)" transform="skewX(-20)"/>' if done else ""
        body = (f'<g opacity="{1 if done else .7}">'
                f'<rect x="1" y="1" width="378" height="118" rx="12" fill="{fill}" stroke="{a}" stroke-opacity=".5"{dash}/>'
                f'<g clip-path="url(#c)">{sheen}</g>{brackets}'
                f'<circle cx="52" cy="60" r="30" fill="{t["bg1"]}" stroke="{a}" stroke-width="1.5"/>'
                f'<text x="52" y="{60 + 6}" text-anchor="middle" font-size="{18 if len(issuer_mark) < 3 else 16}" '
                f'font-weight="700" fill="{a}" class="mono">{issuer_mark}</text>{text}'
                f'<text x="98" y="104" font-size="16" letter-spacing="1.5" fill="{t["muted"]}" class="mono">{issuer}</text>'
                f'{seal}</g>')
        return svg(380, 120, body, style, f"{title}, {issuer.lower()}", defs)
    return build


if __name__ == "__main__":
    write_pair("stack", stack)
    write_pair("stack-mobile", stack_mobile)
    for slug, mark, title, issuer, done in CERTS:
        write_pair(f"cert-{slug}", cert(mark, title, issuer, done))
    for f in OUT.glob("*.svg"):
        ET.parse(f)
    assert all((OUT / f"{n}-{m}.svg").exists() for n in ("stack", "stack-mobile") for m in THEMES)
