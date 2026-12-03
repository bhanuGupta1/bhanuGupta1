"""Builds the career timeline and the security console SVGs. Run: python assets/story.py"""
import textwrap
import xml.etree.ElementTree as ET
from html import escape

from theme import OUT, prism, svg, write_pair

# (title, org, dates, summary, current)
ROLES = [
    ("Digital Systems & AI Coordinator", "Ramwall Group", "Aug 2026 – present",
     "AI workflows and automation across M365, accounting and CRM tools", True),
    ("AI & Full-Stack Software Engineering Intern", "eccuity", "Jun 2026 – present",
     "React, TypeScript, GraphQL and Node on a live fintech platform", True),
    ("AI Systems Technical Lead & Platform Architect", "INZBC industry capstone", "Jul 2026 – present",
     "Tech lead: 133 merged PRs, CI/CD, Docker, PII redaction", True),
    ("Full-Stack Software Engineering Intern", "AI Detectors Limited", "May – Oct 2026",
     "Interview IQ and AutoMark: Spring Boot, Next.js, AWS, Terraform", False),
]

PULSE_STYLE = """
  .beacon { animation: beacon 2.4s ease-out infinite; transform-box: fill-box; transform-origin: center; }
  @keyframes beacon { 0% { transform: scale(.6); opacity: .9; } 100% { transform: scale(2.4); opacity: 0; } }
"""


def node(x, y, t, current):
    out = prism((x, y + 8, 18, 10, ""), t, hero=current)
    if current:
        out += f'<circle class="beacon" cx="{x}" cy="{y - 2}" r="9" fill="none" stroke="{t["accent"]}" stroke-width="2"/>'
    return out


def spine(x, y0, y1, t):
    return (f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}" stroke="{t["accent"]}" stroke-opacity=".45" stroke-width="2"/>'
            f'<circle r="4" fill="{t["accent"]}"><animateMotion dur="4s" repeatCount="indefinite" '
            f'path="M{x},{y0} V{y1}"/></circle>')


def timeline(t, w=1200, step=112, top=70):
    h = top + step * len(ROLES)
    body = [f'<rect width="{w}" height="{h}" rx="16" fill="{t["bg1"]}"/>', spine(60, 30, h - 30, t)]
    for i, (title, org, dates, summary, current) in enumerate(ROLES):
        y = top + i * step
        body.append(node(60, y, t, current))
        body.append(
            f'<text x="110" y="{y}" class="sans" font-size="24" font-weight="700" fill="{t["ink"]}">{escape(title)}</text>'
            f'<text x="110" y="{y + 30}" class="mono" font-size="18" fill="{t["muted"]}">{escape(org)}  ·  {dates}</text>'
            f'<text x="110" y="{y + 58}" class="sans" font-size="18" fill="{t["sub"]}">{escape(summary)}</text>')
    return svg(w, h, "\n".join(body), PULSE_STYLE, "Career timeline")


def timeline_mobile(t, w=600):
    y, body = 70, []
    for title, org, dates, summary, current in ROLES:
        body.append(node(44, y, t, current))
        lines = [(l, "sans", 24, "700", t["ink"]) for l in textwrap.wrap(title, 32)]
        lines += [(org, "mono", 22, "400", t["muted"]), (dates, "mono", 22, "400", t["muted"])]
