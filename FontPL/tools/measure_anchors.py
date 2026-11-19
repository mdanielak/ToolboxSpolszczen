"""Gdzie projektanci stawiają kreskę/kropkę nad konkretną literą (narzędzie deweloperskie).

    python tools/measure_anchors.py FONT_DIR...

Dla każdej litery z gotowym akcentem w krojach wzorcowych mierzy przesunięcie
środka znaku od ``Composer.top_center`` litery, jako ułamek szerokości litery.
Mediany trafiają do ``compose.ACUTE_SHIFT`` (kreski) i ``compose.DOT_SHIFT``
(kropki, klucze z kropką na końcu, np. ``"z."``).
"""

import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fontpl import geometry as g  # noqa: E402
from fontpl.compose import Composer  # noqa: E402
from fontpl.corpus import reference_fonts  # noqa: E402
from fontpl.donors import (  # noqa: E402
    ACUTE_PAIRS_LOWER, ACUTE_PAIRS_UPPER, DOT_PAIRS_LOWER, DOT_PAIRS_UPPER)
from fontpl.profile import FontProfile  # noqa: E402

PAIRS = ACUTE_PAIRS_LOWER + ACUTE_PAIRS_UPPER + DOT_PAIRS_LOWER + DOT_PAIRS_UPPER
DOTTED = {c for c, _ in DOT_PAIRS_LOWER + DOT_PAIRS_UPPER}


def main() -> None:
    values = defaultdict(list)
    for font in reference_fonts(sys.argv[1:], "ćńóśźżĆŃÓŚŹŻ"):
        profile = FontProfile(font)
        composer = Composer(profile)
        for composed, base in PAIRS:
            if not (profile.has(composed) and profile.has(base)):
                continue
            base_box = profile.box(base)
            rest = g.difference(profile.path(composed), profile.path(base))
            box = g.bounds(g.pieces(rest, lambda b, top=base_box.y1: b.y0 > top - 5))
            if box is None:
                continue
            # w kursywie porównujemy w osi pochylenia, nie w pionie
            cx = box.cx - profile.slant * (box.cy - base_box.y1)
            key = base + ("." if composed in DOTTED else "")
            values[key].append((cx - composer.top_center(base)) / base_box.width)
    for key, v in values.items():
        v = sorted(v)
        print(f'    "{key}": {statistics.median(v):+.4f},  # n={len(v)}, '
              f'p10 {v[len(v) // 10]:+.3f} p90 {v[len(v) * 9 // 10]:+.3f}')


if __name__ == "__main__":
    main()
