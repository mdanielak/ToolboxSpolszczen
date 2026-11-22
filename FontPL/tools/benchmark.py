"""Miara jakości: odbudowa polskich liter w krojach, które je mają.

    python tools/benchmark.py FONT_DIR... --mode ascii|latin1 [--limit N] [--sheet out.png]
                          [--zostaw-akcenty] [--zapisz-json plik.json]

Każdy font z kompletem prawdziwych polskich liter jest przycinany tak, jak
wyglądają fonty gier (``ascii``: same znaki ASCII; ``latin1``: do U+00FF, czyli
z ``é``/``ó``, ale bez Latin Extended-A), potem FontPL odbudowuje polskie
litery, a wynik porównujemy z oryginałem projektanta:

* IoU całej litery (1.0 = identyczna),
* IoU samego znaku (to, co dorobione ponad literę bazową) - surowsza miara,
* IoU w pasie znaku (całe litery w wierszach, w których leży znak),
* zgodność szerokości (advance) z oryginałem.

``--zostaw-akcenty`` zostawia w foncie wszystkie akcenty z Latin-1, ale zabiera
``ó``/``Ó`` - wtedy te litery trzeba zbudować z innego dawcy kreski (np. ``é``)
i widać, jak dobrze FontPL przenosi kreskę z dawcy.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fontpl import geometry as g
from fontpl.corpus import family_style, reference_fonts, select, split_of
from fontpl.measure import RANGES, STYLE_LABELS, measure
from fontpl.polish import ALL


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--mode", choices=RANGES, default="ascii")
    ap.add_argument("--limit", type=int, default=200)
    ap.add_argument("--sheet", type=Path)
    ap.add_argument("--chars", default=ALL)
    ap.add_argument("--zostaw-akcenty", action="store_true",
                    help="zostaw akcenty z Latin-1, ale zabierz ó/Ó - mierzy "
                         "przenoszenie kreski z dawcy na inną literę")
    ap.add_argument("--split", choices=("all", "train", "test"), default="all",
                    help="część korpusu: train (kalibracja), test (sprawdzian), all")
    ap.add_argument("--zapisz-json", type=Path,
                    help="zapisz wszystkie pomiary do JSON (na potrzeby show_cases)")
    args = ap.parse_args()

    whole = defaultdict(list)
    mark = defaultdict(list)
    band = defaultdict(list)
    by_style = defaultdict(list)
    methods = defaultdict(lambda: defaultdict(int))
    advance_bad = defaultdict(int)
    shift = defaultdict(list)
    worst = []
    cells = []
    rows = []
    fonts = select(reference_fonts(args.dirs, ALL), args.split)[:args.limit]
    for ref in fonts:
        label = " ".join(family_style(ref))
        try:
            test, cases = measure(ref, args.mode, args.chars,
                                   keep_accents=args.zostaw_akcenty,
                                   keep_paths=args.sheet is not None)
        except Exception as exc:  # benchmark ma iść dalej i pokazać, co padło
            print(f"! {label}: {exc}")
            continue
        for case in cases:
            ch = case.char
            whole[ch].append(case.iou_letter)
            mark[ch].append(case.iou_mark)
            band[ch].append(case.iou_band)
            by_style[case.style].append(case.iou_mark)
            if case.dx or case.dy or case.width_ratio:
                shift[ch].append((case.dx, case.dy, case.width_ratio, case.height_ratio))
            methods[ch][case.method] += 1
            if not case.advance_ok:
                advance_bad[ch] += 1
            worst.append((case.iou_mark, label, ch, case.source))
            rows.append({"label": label, "split": split_of(ref), "char": ch, "base": case.base,
                         "style": case.style, "method": case.method, "source": case.source,
                         "iou_letter": case.iou_letter, "iou_mark": case.iou_mark,
                         "iou_band": case.iou_band,
                         "dx": case.dx, "dy": case.dy,
                         "width_ratio": case.width_ratio, "height_ratio": case.height_ratio,
                         "advance_ok": case.advance_ok})
            if args.sheet:
                sc = 1000 / ref["head"].unitsPerEm
                cells.append((f"{label[:24]} {ch} {case.iou_mark:.2f}",
                              [(g.transformed(case.ref_path, sc, 0, 0, sc), (230, 40, 40, 150)),
                               (g.transformed(case.our_path, sc, 0, 0, sc), (20, 20, 20, 120))]))

    mode = "ascii+latin1(bez ó/Ó)" if args.zostaw_akcenty else args.mode
    print(f"tryb {mode}, część {args.split}, {len(fonts)} krojów")
    print("znak  IoU litery  IoU znaku (med / p10)  IoU paś.  zła szer.  dx    dy    "
          "szer. wys.  metody")
    for ch in args.chars:
        if not whole[ch]:
            continue
        m = sorted(mark[ch])
        print(f"  {ch}   {statistics.mean(whole[ch]):.3f}      {statistics.median(m):.3f} / "
              f"{m[len(m) // 10]:.3f}      {statistics.median(band[ch]):.3f}   "
              f"{advance_bad[ch]:3d}   "
              + " ".join(f"{statistics.median(v[i] for v in shift[ch]):+5.0f}" if i < 2 else
                         f"{statistics.median(v[i] for v in shift[ch]):5.2f}" for i in range(4))
              + "  "
              + ", ".join(f"{k}:{v}" for k, v in methods[ch].items()))
    allm = [v for vs in mark.values() for v in vs]
    allb = [v for vs in band.values() for v in vs]
    if allm:
        print(f"średnio: IoU litery {statistics.mean(v for vs in whole.values() for v in vs):.4f}, "
              f"IoU znaku {statistics.mean(allm):.4f}, IoU paścia {statistics.mean(allb):.4f}")
    if by_style:
        print("w podziale na styl (IoU samego znaku):")
        for style in STYLE_LABELS.values():
            values = sorted(by_style.get(style, []))
            if not values:
                continue
            bad = sum(1 for v in values if v < 0.1)
            print(f"  {style:17s} n={len(values):3d}  mediana {statistics.median(values):.3f}  "
                  f"poniżej 0,10: {bad} ({bad / len(values) * 100:.0f}%)")
    print("najgorsze:")
    for score, label, ch, source in sorted(worst)[:12]:
        print(f"  {score:.2f} {ch} {label} ({source})")
    if args.zapisz_json:
        args.zapisz_json.write_text(json.dumps(rows, ensure_ascii=False, indent=1), "utf-8")
        print(f"zapisano {len(rows)} pomiarów do {args.zapisz_json}")
    if args.sheet:
        from debugdraw import draw
        draw(cells, str(args.sheet), cols=18, cell=150, upm_box=(-150, -300, 900, 950))


if __name__ == "__main__":
    main()
