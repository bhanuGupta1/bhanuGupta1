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
