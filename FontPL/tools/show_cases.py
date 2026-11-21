"""Podgląd przypadków benchmarku: oryginał vs FontPL (narzędzie deweloperskie).

    python tools/show_cases.py out.png --worst 12 [--mode ascii] [--chars "ąę"]
    python tools/show_cases.py out.png "DejaVu Serif Italic:ĄĘ" "Nimbus Roman Italic:ę"

Czerwony = litera narysowana przez projektanta, czarny = odbudowana przez FontPL.

``--worst N`` bierze N najgorszych przypadków z benchmarku (najniższe IoU
samego znaku) zamiast ręcznie wpisywanych par ``krój:znaki``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from debugdraw import draw  # noqa: E402

from fontpl import geometry as g  # noqa: E402
from fontpl.corpus import family_style, reference_fonts, system_font_dirs  # noqa: E402
from fontpl.measure import RANGES, measure  # noqa: E402
from fontpl.polish import ALL  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("cases", nargs="*", help='"Rodzina Styl:znaki"')
    ap.add_argument("--mode", choices=RANGES, default="ascii")
    ap.add_argument("--dirs", nargs="*", default=None)
    ap.add_argument("--worst", type=int, metavar="N",
                    help="narysuj N najgorszych przypadków z benchmarku")
    ap.add_argument("--chars", default=ALL, help="ograniczenie znaków (z --worst)")
    ap.add_argument("--style", choices=("bezszeryfowy", "szeryfowy", "pochyły"),
                    help="ograniczenie stylu (z --worst)")
    ap.add_argument("--limit", type=int, default=200, help="ile krojów sprawdzić")
    args = ap.parse_args()

    if not args.cases and not args.worst:
        raise SystemExit("podaj przypadki \"Krój Styl:znaki\" albo --worst N")

    wanted = {}
    for case in args.cases:
        name, _, chars = case.rpartition(":")
        wanted[name.strip()] = chars

    cells = []
    for ref in reference_fonts(args.dirs or system_font_dirs(), ALL)[:args.limit]:
        label = " ".join(family_style(ref))
        if wanted and label not in wanted:
            continue
        try:
            test, cases = measure(ref, args.mode, ALL, keep_paths=True)
        except Exception as exc:
            print(f"! {label}: {exc}")
            continue
        k = 1000 / ref["head"].unitsPerEm
        for case in cases:
            if wanted:
                if label not in wanted or case.char not in wanted[label]:
                    continue
            else:
                if case.char not in args.chars or (args.style and case.style != args.style):
                    continue
            cells.append((f"{label[:26]} {case.char} {case.iou_mark:.2f} "
                          f"{case.style} ({case.source})",
                          [(g.transformed(case.ref_path, k, 0, 0, k), (230, 40, 40, 150)),
                           (g.transformed(case.our_path, k, 0, 0, k), (20, 20, 20, 120))],
                          case.iou_mark))

    if args.worst:
        cells = sorted(cells, key=lambda c: c[2])[:args.worst]
    if not cells:
        raise SystemExit("nie znaleziono żadnego z podanych krojów")
    draw([(c[0], c[1]) for c in cells], args.out, cell=320, cols=4,
         upm_box=(-200, -350, 900, 950))
    print(args.out)


if __name__ == "__main__":
    main()
