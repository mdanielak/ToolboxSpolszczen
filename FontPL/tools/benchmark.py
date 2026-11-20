"""Miara jakości: odbudowa polskich liter w krojach, które je mają.

    python tools/benchmark.py FONT_DIR... --mode ascii|latin1 [--limit N] [--sheet out.png]

Każdy font z kompletem prawdziwych polskich liter jest przycinany tak, jak
wyglądają fonty gier (``ascii``: same znaki ASCII; ``latin1``: do U+00FF, czyli
z ``é``/``ó``, ale bez Latin Extended-A), potem FontPL odbudowuje polskie
litery, a wynik porównujemy z oryginałem projektanta:

* IoU całej litery (1.0 = identyczna),
* IoU samego znaku (to, co dorobione ponad literę bazową) - surowsza miara,
* zgodność szerokości (advance) z oryginałem.
"""

from __future__ import annotations

import argparse
import io
import logging
import statistics
import sys
from collections import defaultdict
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fontpl import geometry as g  # noqa: E402
from fontpl.corpus import family_style, reference_fonts  # noqa: E402
from fontpl.fix import Options, fix_face  # noqa: E402
from fontpl.polish import ALL  # noqa: E402
from fontpl.profile import FontProfile  # noqa: E402

RANGES = {"ascii": range(0x20, 0x7F), "latin1": range(0x20, 0x100)}
# subsetter ostrzega o każdej nieznanej tabeli (PCLT, FFTM...) - to szum
logging.getLogger("fontTools.subset").setLevel(logging.ERROR)


def stripped(font: TTFont, mode: str) -> TTFont:
    buf = io.BytesIO()
    font.save(buf)
    clone = TTFont(io.BytesIO(buf.getvalue()))
    opts = subset.Options()
    opts.layout_features = ["*"]
    opts.glyph_names = True
    opts.notdef_outline = True
    opts.name_IDs = ["*"]
    opts.drop_tables = []
    opts.hinting = True
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=list(RANGES[mode]))
    sub.subset(clone)
    out = io.BytesIO()
    clone.save(out)
    return TTFont(io.BytesIO(out.getvalue()))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--mode", choices=RANGES, default="ascii")
    ap.add_argument("--limit", type=int, default=200)
    ap.add_argument("--sheet", type=Path)
    ap.add_argument("--chars", default=ALL)
    args = ap.parse_args()

    whole = defaultdict(list)
    mark = defaultdict(list)
    by_style = defaultdict(list)
    methods = defaultdict(lambda: defaultdict(int))
    advance_bad = defaultdict(int)
    shift = defaultdict(list)
    worst = []
    cells = []
    fonts = reference_fonts(args.dirs, ALL)[:args.limit]
    for ref in fonts:
        label = " ".join(family_style(ref))
        try:
            test = stripped(ref, args.mode)
            result = fix_face(test, Options(chars=args.chars, twin_dirs=None))
        except Exception as exc:  # benchmark ma iść dalej i pokazać, co padło
            print(f"! {label}: {exc}")
            continue
        rp, tp = FontProfile(ref), FontProfile(test)
        style = "pochyły" if abs(rp.slant) > 0.05 else ("szeryfowy" if rp.serif else "bezszeryfowy")
        for built in result.built:
            ch = built.letter.char
            real = rp.path(ch)
            base = rp.path(built.letter.base)
            ours = tp.path(ch)
            whole[ch].append(g.iou(ours, real))
            real_mark, our_mark = g.difference(real, base), g.difference(ours, base)
            value = g.iou(our_mark, real_mark)
            mark[ch].append(value)
            by_style[style].append(value)
            rb, ob = g.bounds(real_mark), g.bounds(our_mark)
            if rb and ob:
                k = 1000 / rp.upm
                shift[ch].append(((ob.cx - rb.cx) * k, (ob.cy - rb.cy) * k,
                                  ob.width / rb.width, ob.height / rb.height))
            methods[ch][built.method] += 1
            if rp.advance(rp.glyph_name(ch)) != tp.advance(tp.glyph_name(ch)):
                advance_bad[ch] += 1
            worst.append((mark[ch][-1], label, ch, built.source))
            if args.sheet:
                sc = 1000 / rp.upm
                cells.append((f"{label[:24]} {ch} {mark[ch][-1]:.2f}",
                              [(g.transformed(real, sc, 0, 0, sc), (230, 40, 40, 150)),
                               (g.transformed(ours, sc, 0, 0, sc), (20, 20, 20, 120))]))

    print(f"tryb {args.mode}, {len(fonts)} krojów")
    print("znak  IoU litery  IoU znaku (med / p10)  zła szer.  dx    dy    szer. wys.  metody")
    for ch in args.chars:
        if not whole[ch]:
            continue
        m = sorted(mark[ch])
        print(f"  {ch}   {statistics.mean(whole[ch]):.3f}      {statistics.median(m):.3f} / "
              f"{m[len(m) // 10]:.3f}          {advance_bad[ch]:3d}   "
              + " ".join(f"{statistics.median(v[i] for v in shift[ch]):+5.0f}" if i < 2 else
                         f"{statistics.median(v[i] for v in shift[ch]):5.2f}" for i in range(4))
              + "  "
              + ", ".join(f"{k}:{v}" for k, v in methods[ch].items()))
    allm = [v for vs in mark.values() for v in vs]
    if allm:
        print(f"średnio: IoU litery {statistics.mean(v for vs in whole.values() for v in vs):.4f}, "
              f"IoU znaku {statistics.mean(allm):.4f}")
    if by_style:
        print("w podziale na styl (IoU samego znaku):")
        for style in ("bezszeryfowy", "szeryfowy", "pochyły"):
            values = sorted(by_style.get(style, []))
            if not values:
                continue
            bad = sum(1 for v in values if v < 0.1)
            print(f"  {style:12s} n={len(values):3d}  mediana {statistics.median(values):.3f}  "
                  f"poniżej 0,10: {bad} ({bad / len(values) * 100:.0f}%)")
    print("najgorsze:")
    for score, label, ch, source in sorted(worst)[:12]:
        print(f"  {score:.2f} {ch} {label} ({source})")
    if args.sheet:
        from debugdraw import draw
        draw(cells, str(args.sheet), cols=18, cell=150, upm_box=(-150, -300, 900, 950))


if __name__ == "__main__":
    main()
