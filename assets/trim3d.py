"""Removes the star and fork counters from the generated 3D contribution charts."""
import re
from pathlib import Path

COUNTER = re.compile(r'<g transform="translate\([^)]*\), scale\(2\)"><path [^>]*></path></g>'
                     r'<text [^>]*>[^<]*(?:<title>[^<]*</title>)?</text>')

for path in (Path(__file__).parent.parent / "profile-3d-contrib").glob("*.svg"):
    text = path.read_text(encoding="utf-8")
    trimmed, n = COUNTER.subn("", text)
    # The icon-plus-count pairs are the star and fork totals; anything else means the upstream markup changed.
    assert n in (0, 2), f"{path.name}: expected 2 counters, found {n}"
    path.write_text(trimmed, encoding="utf-8")
