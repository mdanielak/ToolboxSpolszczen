"""Niezależna kontrola miary: wektor (kontury) vs raster (FreeType).

    python tools/raster_check.py FONT_DIR... [--limit N] [--mode ascii|latin1]
                              [--zostaw-akcenty] [--size 96]

Dla każdej odbudowanej litery liczymy dwie niezależne miary:
* wektorową (IoU konturów, jak w benchmarku),
* rastrową (IoU pikseli po rasteryzacji w FreeType).

Jeśli obie agree (współczynnik korelacji wysoki, różnice małe), to wektorowa
miara nie kłamie. Jeśli się rozjeżdżają - trzeba sprawdzić, która jest
zepsuta; najczęściej wektorowa (geometria boolowska potrafi gubić pole).
"""

from __future__ import annotations

import argparse
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fontpl import raster  # noqa: E402
from fontpl.corpus import family_style, reference_fonts  # noqa: E402
from fontpl.measure import RANGES, measure  # noqa: E402
from fontpl.polish import ALL  # noqa: E402


def spearman(xs: list[float], ys: list[float]) -> float:
    """Korelacja rangowa (Pearson na rangach) - bez zależności od scipy."""
    def ranks(values: list[float]) -> list[float]:
        order = sorted(range(len(values)), key=lambda i: values[i])
        out = [0.0] * len(values)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
                j += 1
            average = (i + j) / 2 + 1
            for k in range(i, j + 1):
                out[order[k]] = average
            i = j + 1
        return out
    rx, ry = ranks(xs), ranks(ys)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else 0.0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--mode", choices=RANGES, default="ascii")
    ap.add_argument("--limit", type=int, default=200)
    ap.add_argument("--chars", default=ALL)
    ap.add_argument("--size", type=int, default=raster.DEFAULT_SIZE)
    ap.add_argument("--zostaw-akcenty", action="store_true")
    args = ap.parse_args()

    by_char = defaultdict(list)
    rows = []
    fonts = reference_fonts(args.dirs, ALL)[:args.limit]
    for ref in fonts:
        label = " ".join(family_style(ref))
        try:
            test, cases = measure(ref, args.mode, args.chars,
                                   keep_accents=args.zostaw_akcenty)
            ref_data = raster.font_bytes(ref)
            our_data = raster.font_bytes(test)
        except Exception as exc:
            print(f"! {label}: {exc}")
            continue
        for case in cases:
            try:
                base_mask = raster.render_mask(ref_data, case.base, args.size)
                real = raster.mark_mask(ref_data, case.char, case.base,
                                        args.size, base_mask=base_mask)
                ours = raster.mark_mask(our_data, case.char, case.base,
                                        args.size, base_mask=base_mask)
                value = raster.raster_iou(ours, real)
            except Exception as exc:
                print(f"! {label} {case.char}: {exc}")
                continue
            by_char[case.char].append((case.iou_mark, value))
            rows.append((case.iou_mark, value, label, case.char))

    if not rows:
        raise SystemExit("nie udało się zmierzyć nic")
    vec = [r[0] for r in rows]
    pix = [r[1] for r in rows]
    print(f"{len(rows)} pomiarów w {len(fonts)} krojach "
          f"(rozmiar {args.size} px na em)\n")
    print("znak  n   wektor (med)  raster (med)  różnica")
    for ch in args.chars:
        pairs = by_char.get(ch)
        if not pairs:
            continue
        v = statistics.median(p[0] for p in pairs)
        r = statistics.median(p[1] for p in pairs)
        print(f"  {ch}  {len(pairs):3d}      {v:.3f}        {r:.3f}      {r - v:+.3f}")
    print(f"\nkorelacja rangowa (Spearman) między miarami: {spearman(vec, pix):+.3f}")
    print(f"średnia różnica (raster - wektor): "
          f"{statistics.mean(p - v for v, p in zip(vec, pix)):+.3f}")
    diffs = [abs(v - p) for v, p in zip(vec, pix)]
    print(f"średnia bezwzględna różnica: {statistics.mean(diffs):.3f}, "
          f"największa: {max(diffs):.3f}")
    print("\nnajwiększe rozjazdy:")
    for v, p, label, ch in sorted(rows, key=lambda r: -abs(r[0] - r[1]))[:12]:
        print(f"  {ch} {label[:30]:30} wektor {v:.3f}  raster {p:.3f}  różnica {p - v:+.3f}")


if __name__ == "__main__":
    main()
