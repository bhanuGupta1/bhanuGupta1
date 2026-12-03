"""Builds terminal-{dark,light}.svg and terminal-mobile-{dark,light}.svg from stats.json. Run: python assets/terminal.py"""
import json
import textwrap
from datetime import datetime, timezone
from html import escape

from theme import OUT, svg, write_pair

LOGO = [
    "      ________",
    "     /        \\",
    "    /   ____   \\",
    "   /   / AI \\   \\",
    "   \\   \\____/   /",
    "    \\          /",
    "     \\________/",
]
MOBILE_COLS = 36
STYLE = """
  .line { animation: show .5s ease-out both; }
  .cursor { animation: blink 1s steps(1) infinite; }
  @keyframes show { from { opacity: 0; transform: translateX(-6px); } to { opacity: 1; transform: none; } }
  @keyframes blink { 50% { opacity: 0; } }
"""
LABEL = "Terminal card: Bhanu Gupta, AI and full-stack engineer in Auckland, with GitHub stats"


def ago(iso):
    hours = int((datetime.now(timezone.utc) - datetime.fromisoformat(iso.replace("Z", "+00:00"))).total_seconds() // 3600)
    return f"{hours}h ago" if hours < 48 else f"{hours // 24}d ago"


def rows(stats):
    langs = " · ".join(f"{name} {pct:g}%" for name, pct in stats["languages"][:3])
    return [
        ("Role", "AI & full-stack engineer"),
        ("Focus", "applied AI · LLM security · test automation"),
        ("Contribs (12m)", f'{stats["contributions_year"]:,}'),
        ("Repos", str(stats["repos"])),
        ("Languages", langs),
        ("Last push", ago(stats["last_push"]) if stats["last_push"] else "n/a"),
        ("Uptime", "BIT, Otago Polytechnic · Dec 2026"),
    ]


def chrome(t, w, h):
    return f'''<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{t["bg1"]}" stroke="{t["edge"]}" stroke-opacity=".35"/>
<rect x="1" y="1" width="{w - 2}" height="36" rx="14" fill="{t["bg2"]}"/>
<rect x="1" y="24" width="{w - 2}" height="13" fill="{t["bg2"]}"/>
<circle cx="26" cy="19" r="6" fill="#f87171"/><circle cx="46" cy="19" r="6" fill="#fbbf24"/><circle cx="66" cy="19" r="6" fill="#34d399"/>
<text x="{w / 2}" y="24" text-anchor="middle" class="mono" font-size="14" fill="{t["muted"]}">bhanu@auckland-nz: ~/neofetch</text>'''

