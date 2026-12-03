"""Writes a 3D contribution model into README.md between the stl markers. Run: python assets/stl.py"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).parent.parent
START, END = "<!-- stl:start -->", "<!-- stl:end -->"


def facet(a, b, c):
    ux, uy, uz = (b[i] - a[i] for i in range(3))
    vx, vy, vz = (c[i] - a[i] for i in range(3))
    n = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
    size = math.sqrt(sum(x * x for x in n)) or 1
    v = "\n".join(f"vertex {p[0]:g} {p[1]:g} {p[2]:g}" for p in (a, b, c))
    return f"facet normal {n[0] / size:.3f} {n[1] / size:.3f} {n[2] / size:.3f}\nouter loop\n{v}\nendloop\nendfacet"


def box(x, y, w, d, h):
    """Top and four sides; the floor plate hides the bottoms, so they are skipped to keep the file small."""
    p = [(x, y, 0), (x + w, y, 0), (x + w, y + d, 0), (x, y + d, 0)]
    q = [(px, py, h) for px, py, _ in p]
    out = [facet(q[0], q[1], q[2]), facet(q[0], q[2], q[3])]
    for i in range(4):
        j = (i + 1) % 4
        out += [facet(p[i], p[j], q[j]), facet(p[i], q[j], q[i])]
    return out


def tower(cx, cy, r, h, sides=8):
    """Sky Tower: an octagonal shaft topped with a wider pod and a thin needle."""
    out = []
    for z0, z1, rad in ((0, h * .72, r), (h * .72, h * .8, r * 2.4), (h * .8, h, r * .35)):
        ring = [(cx + rad * math.cos(2 * math.pi * k / sides), cy + rad * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
        for k in range(sides):
            (ax, ay), (bx, by) = ring[k], ring[(k + 1) % sides]
            out += [facet((ax, ay, z0), (bx, by, z0), (bx, by, z1)), facet((ax, ay, z0), (bx, by, z1), (ax, ay, z1))]
            out.append(facet((cx, cy, z1), (ax, ay, z1), (bx, by, z1)))
    return out


def model(daily):
    weeks = [sum(d["count"] for d in daily[i:i + 7]) for i in range(len(daily) - 364, len(daily), 7)]
    peak = max(max(weeks), 1)
    # 13 weeks per row, one row per quarter, so the year reads as four city blocks.
    out = box(-3, -3, 13 * 4 + 4, 4 * 6 + 4, .6)
    for i, c in enumerate(weeks):
        if c:
            out += box((i % 13) * 4, (i // 13) * 6, 3.2, 4.6, 1 + 30 * math.log1p(c) / math.log1p(peak))
    out += tower(13 * 4 + 8, 12, 1.4, 55)
    return "solid contributions\n" + "\n".join(out) + "\nendsolid contributions"


stats = json.loads((ROOT / "assets" / "stats.json").read_text(encoding="utf-8"))
block = f"{START}\n```stl\n{model(stats['daily'])}\n```\n{END}"
readme = ROOT / "README.md"
text = readme.read_text(encoding="utf-8")
assert START in text and END in text, "README is missing the stl markers"
head, rest = text.split(START, 1)
readme.write_text(head + block + rest.split(END, 1)[1], encoding="utf-8")
print(f"stl block {len(block) // 1024} KB")
