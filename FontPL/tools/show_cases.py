"""Podgląd konkretnych przypadków benchmarku: oryginał vs FontPL (narzędzie deweloperskie).

    python tools/show_cases.py out.png "DejaVu Serif Italic:ĄĘ" "Nimbus Roman Italic:ę" --mode ascii

Czerwony = litera narysowana przez projektanta, czarny = odbudowana przez FontPL.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from benchmark import RANGES, stripped  # noqa: E402
from debugdraw import draw  # noqa: E402

from fontpl import geometry as g  # noqa: E402
from fontpl.corpus import family_style, reference_fonts, system_font_dirs  # noqa: E402
from fontpl.fix import Options, fix_face  # noqa: E402
from fontpl.polish import ALL, BY_CHAR  # noqa: E402
from fontpl.profile import FontProfile  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("cases", nargs="+", help='"Rodzina Styl:znaki"')
    ap.add_argument("--mode", choices=RANGES, default="ascii")
    ap.add_argument("--dirs", nargs="*", default=None)
    args = ap.parse_args()

    wanted = {}
    for case in args.cases:
        name, _, chars = case.rpartition(":")
        wanted[name.strip()] = chars
    cells = []
    for ref in reference_fonts(args.dirs or system_font_dirs(), ALL):
        label = " ".join(family_style(ref))
        if label not in wanted:
            continue
        test = stripped(ref, args.mode)
        fix_face(test, Options(twin_dirs=None))
        rp, tp = FontProfile(ref), FontProfile(test)
        k = 1000 / rp.upm
        for ch in wanted[label]:
            real, ours = rp.path(ch), tp.path(ch)
            base = rp.path(BY_CHAR[ch].base)
            iou = g.iou(g.difference(ours, base), g.difference(real, base))
            cells.append((f"{label[:26]} {ch} {iou:.2f} slant {rp.slant:+.2f}",
                          [(g.transformed(real, k, 0, 0, k), (230, 40, 40, 150)),
                           (g.transformed(ours, k, 0, 0, k), (20, 20, 20, 120))]))
    if not cells:
        raise SystemExit("nie znaleziono żadnego z podanych krojów")
    draw(cells, args.out, cell=320, cols=4, upm_box=(-200, -350, 900, 950))
    print(args.out)


if __name__ == "__main__":
    main()
