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


def logo(t, x, y, lh):
    lines = "".join(f'<text x="{x}" y="{y + i * lh}" xml:space="preserve">{escape(line)}</text>' for i, line in enumerate(LOGO))
    return f'<g class="mono" font-size="22" fill="{t["accent"]}" font-weight="700">{lines}</g>'


def header(t, x, y):
    return (f'<text x="{x}" y="{y}" class="line" style="animation-delay:0s">'
            f'<tspan fill="{t["accent"]}" font-weight="700">bhanu</tspan><tspan fill="{t["muted"]}">@</tspan>'
            f'<tspan fill="{t["accent"]}" font-weight="700">auckland-nz</tspan></text>'
            f'<rect x="{x}" y="{y + 12}" width="236" height="2" fill="{t["muted"]}" opacity=".5"/>')


def row(t, x, y, delay, key, value):
    k = (f'<tspan fill="{t["accent"]}" font-weight="700">{escape(key)}</tspan><tspan fill="{t["muted"]}">: </tspan>'
         if key else "")
    return (f'<text x="{x}" y="{y}" class="line" style="animation-delay:{delay:.2f}s" xml:space="preserve">'
            f'{k}<tspan fill="{t["ink"]}">{escape(value)}</tspan></text>')


def build(t, stats):
    w, h, lh, x0, y0 = 1200, 340, 28, 330, 96
    lines = [header(t, x0, y0 - lh)]
    lines += [row(t, x0, y0 + 24 + i * lh, 0.25 * (i + 1), k, v) for i, (k, v) in enumerate(rows(stats))]
    cursor_y = y0 + 24 + len(rows(stats)) * lh
    body = (chrome(t, w, h) + logo(t, 44, 120, 30) + f'<g class="mono" font-size="20">{"".join(lines)}</g>'
            f'<rect x="{x0}" y="{cursor_y - 18}" width="12" height="22" fill="{t["accent"]}" class="cursor"/>')
    return svg(w, h, body, style=STYLE, label=LABEL)


def build_mobile(t, stats):
    w, lh, x0 = 600, 32, 36
    y = 300
    lines = [header(t, x0, y)]
    y += 50
    for i, (key, value) in enumerate(rows(stats)):
        wrapped = textwrap.wrap(value, MOBILE_COLS - len(key) - 2) or [""]
        assert len(key) + 2 + max(map(len, wrapped)) <= MOBILE_COLS, f"{key} does not fit {MOBILE_COLS} columns"
        lines.append(row(t, x0, y, 0.2 * (i + 1), key, wrapped[0]))
        for extra in wrapped[1:]:
            y += lh
            lines.append(row(t, x0, y, 0.2 * (i + 1), "", "  " + extra))
        y += lh
    h = y + 30
    body = (chrome(t, w, h) + logo(t, 180, 92, 28) + f'<g class="mono" font-size="22">{"".join(lines)}</g>'
            f'<rect x="{x0}" y="{y - 20}" width="13" height="24" fill="{t["accent"]}" class="cursor"/>')
    return svg(w, h, body, style=STYLE, label=LABEL)


if __name__ == "__main__":
    stats = json.loads((OUT / "stats.json").read_text(encoding="utf-8"))
    write_pair("terminal", lambda t: build(t, stats))
    write_pair("terminal-mobile", lambda t: build_mobile(t, stats))
