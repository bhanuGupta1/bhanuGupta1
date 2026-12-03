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


LABEL_RADAR = "Threat radar: OWASP LLM Top 10 and MITRE ATLAS techniques, highlighting the ones Bhanu's projects defend against"


def radar(t):
    w, h = 1200, 420
    body = (panel(w, h, t) + scope(t, 230, 210, 170, 14)
            + f'<text x="470" y="72" class="sans glitch" font-size="32" font-weight="700" letter-spacing="3" fill="{t["ink"]}">THREAT SURFACE</text>'
            + f'<text x="470" y="100" class="mono" font-size="16" letter-spacing="1.5" fill="{t["muted"]}">OWASP LLM TOP 10 · MITRE ATLAS · DEFENDED IN CODE</text>'
            + threat_rows(t, 470, 145, 34, 17, True))
    return svg(w, h, body, FRAME, LABEL_RADAR, radar_defs(t))


def radar_mobile(t):
    w, h = 600, 660
    body = (panel(w, h, t)
            + f'<text x="40" y="58" class="sans glitch" font-size="34" font-weight="700" letter-spacing="3" fill="{t["ink"]}">THREAT SURFACE</text>'
            + scope(t, 300, 250, 150, 18) + threat_rows(t, 40, 448, 28, 20, False))
    return svg(w, h, body, FRAME, LABEL_RADAR, radar_defs(t))


def race(t):
    w, h = 1200, 230
    pw = STATS["playwright"]
    rec, ci = pw["recorded"], pw["ci"]
    x0, x1 = 210, 930
    total = rec["per_browser"] * rec["browsers"]
    lanes = []
    for i, name in enumerate(("CHROMIUM", "FIREFOX", "WEBKIT")):
        y = 88 + i * 44
        lanes.append(
            f'<text x="40" y="{y + 6}" class="mono" font-size="18" letter-spacing="1.5" fill="{t["sub"]}">{name}</text>'
            f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{t["edge"]}" stroke-opacity=".2" stroke-width="2"/>'
            f'<rect class="laser" style="animation-delay:{i * .25:.2f}s" x="{x0}" y="{y - 3}" width="140" height="6" rx="3" fill="url(#laser)"/>'
            f'<text x="{x1 + 30}" y="{y + 6}" class="mono" font-size="18" fill="{t["good"]}">✔ {rec["per_browser"]} PASSED</text>')
    date = datetime.fromisoformat(ci["date"].replace("Z", "+00:00"))
    body = (panel(w, h, t)
            + f'<text x="40" y="44" class="mono" font-size="18" letter-spacing="1.5" fill="{t["ink"]}">PLAYWRIGHT · {rec["browsers"]} BROWSERS · {total} PASSED · {rec["total_minutes"]} MIN</text>'
            + f'<text x="{w - 40}" y="44" text-anchor="end" class="mono" font-size="14" letter-spacing="1.5" fill="{t["muted"]}">LAST RECORDED RUN</text>'
            + f'<line x1="{x1}" y1="66" x2="{x1}" y2="{88 + 2 * 44 + 20}" stroke="{t["accent"]}" stroke-dasharray="4 4"/>'
            + "".join(lanes)
            + f'<text x="40" y="{h - 16}" class="mono" font-size="14" letter-spacing="1" fill="{t["muted"]}">'
              f'CI · CHROMIUM · PASSED {f"{date:%d %b %Y}".upper()} · {ci["job_seconds"]} S JOB</text>')
    style = f"""
  .laser {{ animation: race 3.2s cubic-bezier(.3,.7,.2,1) infinite; }}
  @keyframes race {{ 0% {{ transform: translateX(0); opacity: 0; }} 8% {{ opacity: 1; }} 70% {{ transform: translateX({x1 - x0 - 140}px); opacity: 1; }} 100% {{ transform: translateX({x1 - x0 - 140}px); opacity: 0; }} }}
"""
    defs = bg(t) + (f'<linearGradient id="laser" x1="0" x2="1"><stop offset="0" stop-color="{t["accent"]}" stop-opacity="0"/>'
                    f'<stop offset="1" stop-color="{t["accent"]}"/></linearGradient>')
    return svg(w, h, body, style, f"Playwright run: {total} tests passed across Chromium, Firefox and WebKit", defs)


WMO = {0: "CLEAR", 1: "MAINLY CLEAR", 2: "PARTLY CLOUDY", 3: "OVERCAST", 45: "FOG", 48: "FOG", 51: "DRIZZLE", 53: "DRIZZLE",
       55: "DRIZZLE", 61: "RAIN", 63: "RAIN", 65: "HEAVY RAIN", 80: "SHOWERS", 81: "SHOWERS", 82: "HEAVY SHOWERS",
       95: "THUNDERSTORM"}


def harbour(t):
    w, h = 1200, 120
    wx = STATS.get("weather")
    parts = [f'<text x="40" y="48" class="mono" font-size="18" letter-spacing="2" fill="{t["accent"]}">AUCKLAND HARBOUR</text>',
             f'<text x="40" y="78" class="mono" font-size="14" letter-spacing="1.5" fill="{t["muted"]}">36.85°S · 174.76°E</text>']
    arc = ""
    if wx:
        now = datetime.fromisoformat(wx["time"])
        rise, sset = datetime.fromisoformat(wx["sunrise"]), datetime.fromisoformat(wx["sunset"])
        cells = [("AS OF", f"{now:%H:%M}"), ("AIR", f'{wx["temp_c"]:.0f}°C'), ("WIND", f'{wx["wind_kmh"]:.0f} KM/H'),
                 ("SKY", WMO.get(wx["code"], "—"))]
        for i, (k, v) in enumerate(cells):
            x = 330 + i * 165
            parts.append(f'<text x="{x}" y="46" class="mono" font-size="13" letter-spacing="2" fill="{t["muted"]}">{k}</text>'
                         f'<text x="{x}" y="76" class="mono" font-size="20" fill="{t["ink"]}">{v}</text>')
        day = rise <= now <= sset
        # Fraction across the day arc, or across the night arc for the moon.
        if day:
            f = (now - rise) / (sset - rise)
        else:
            night = (24 * 3600 - (sset - rise).total_seconds())
            since = ((now - sset).total_seconds()) % (24 * 3600)
            f = since / night
        cx, cy, r = 1070, 84, 52
        bx, by = cx - r * math.cos(math.pi * f), cy - r * math.sin(math.pi * f) * .9
        body_colour = "#fbbf24" if day else t["sub"]
        arc = (f'<path d="M{cx - r},{cy} A{r},{r * .9} 0 0 1 {cx + r},{cy}" fill="none" stroke="{t["edge"]}" stroke-opacity=".35" stroke-dasharray="3 5"/>'
               f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="8" fill="{body_colour}"/>'
               f'<text x="{cx}" y="26" text-anchor="middle" class="mono" font-size="12" letter-spacing="1" fill="{t["muted"]}">'
               f'{"SUNSET" if day else "SUNRISE"} {(sset if day else rise):%H:%M}</text>')
    wave = "M0,0 " + " ".join(f"q20,-8 40,0 q20,8 40,0" for _ in range(40))
    parts.append(f'<g transform="translate(0,104)"><path class="wave" d="{wave}" fill="none" stroke="{t["accent"]}" stroke-opacity=".5" stroke-width="2"/></g>')
    style = """
  .wave { animation: drift 6s linear infinite; }
  @keyframes drift { to { transform: translateX(-80px); } }
"""
    return svg(w, h, panel(w, h, t) + "".join(parts) + arc, style,
               "Auckland harbour instrument strip with local time and weather", bg(t))


FLIGHTS = [
    ("PH-577", "PROOFHIRE SHIELD", "LIVE"), ("PI-055", "PROMPT DEFENCE", "LIVE"), ("AT-866", "AT DELAY PROPHET", "LIVE"),
    ("QA-087", "QA AUTOMATION", "ON TIME"), ("RW-026", "RAMWALL CRM", "LIVE"), ("EC-043", "ECCUITY E2E", "BOARDING"),
    ("IZ-209", "INZBC PLATFORM", "LANDED"),
]
FLAP = """
  .flap { transform-box: fill-box; transform-origin: center; animation: flap 7s ease-in-out infinite; }
  @keyframes flap { 0% { transform: scaleY(0); } 6%, 92% { transform: scaleY(1); } 100% { transform: scaleY(1); } }
"""


def tiles(t, x, y, text, size, colour, delay):
    cw, ch = size * 1.1, size * 1.5
    out = []
    for i, c in enumerate(text):
        cx = x + i * (cw + 2)
        out.append(f'<g class="flap" style="animation-delay:{delay + i * .03:.2f}s">'
                   f'<rect x="{cx:.1f}" y="{y - ch * .78:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="2" fill="{t["bg1"]}" stroke="{t["edge"]}" stroke-opacity=".18"/>'
                   f'<line x1="{cx:.1f}" y1="{y - ch * .78 + ch / 2:.1f}" x2="{cx + cw:.1f}" y2="{y - ch * .78 + ch / 2:.1f}" stroke="{t["bg2"]}" stroke-width="1"/>'
                   + (f'<text x="{cx + cw / 2:.1f}" y="{y:.1f}" text-anchor="middle" class="mono" font-size="{size}" font-weight="700" fill="{colour}">{escape(c)}</text>' if c != " " else "")
                   + "</g>")
    return "".join(out)


def status_colour(t, s):
    return t["accent"] if s == "BOARDING" else t["good"]


LABEL_DEP = "Departures board listing Bhanu's projects and their status"


def departures(t):
    w, h = 1200, 340
    out = [panel(w, h, t),
           f'<text x="40" y="46" class="mono" font-size="16" letter-spacing="3" fill="{t["muted"]}">FLIGHT</text>',
           f'<text x="220" y="46" class="mono" font-size="16" letter-spacing="3" fill="{t["muted"]}">DESTINATION</text>',
           f'<text x="800" y="46" class="mono" font-size="16" letter-spacing="3" fill="{t["muted"]}">STATUS</text>']
    for i, (fl, dest, st) in enumerate(FLIGHTS):
        y = 92 + i * 36
        out += [tiles(t, 40, y, fl, 20, t["accent"], i * .2), tiles(t, 220, y, dest, 20, t["ink"], i * .2 + .1),
                tiles(t, 800, y, st, 20, status_colour(t, st), i * .2 + .2)]
    return svg(w, h, "".join(out), FLAP, LABEL_DEP, bg(t))


def departures_mobile(t):
    w, h = 600, 600
    out = [panel(w, h, t),
           f'<text x="32" y="48" class="mono" font-size="20" letter-spacing="3" fill="{t["muted"]}">DEPARTURES</text>']
    for i, (fl, dest, st) in enumerate(FLIGHTS):
        y = 100 + i * 72
        out += [tiles(t, 32, y, fl, 22, t["accent"], i * .2),
                tiles(t, 600 - 32 - len(st) * (22 * 1.1 + 2), y, st, 22, status_colour(t, st), i * .2 + .1),
                tiles(t, 32, y + 34, dest, 22, t["ink"], i * .2 + .2)]
    return svg(w, h, "".join(out), FLAP, LABEL_DEP, bg(t))


if __name__ == "__main__":
    write_pair("radar", radar)
    write_pair("radar-mobile", radar_mobile)
    write_pair("race", race)
    write_pair("harbour", harbour)
    write_pair("departures", departures)
    write_pair("departures-mobile", departures_mobile)
