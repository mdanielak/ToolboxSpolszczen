"""Dopasowanie przenoszenia kreski z dawcy (narzędzie deweloperskie).

    python tools/fit_accent_transfer.py FONT_DIR... [--split train]

Dla każdej pary (litera dawcy -> litera docelowa), np. ``e -> c`` (kreska z ``é``
na ``ć``), mierzy na prawdziwych krojach położenie kreski względem dwóch punktów
odniesienia litery: ``top`` (``Composer.top_center``) i ``box`` (środek ramki).
Model: położenie celu = mediana celu + w * (odchylenie dawcy od jego mediany).
Punkt odniesienia i wagę wybieramy walidacją leave-one-out na części ``train``
(sprawdzian zostaje nietknięty). Wynik: gotowa do wklejenia tabela
``ACUTE_TRANSFER`` dla ``fontpl/compose.py``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fontpl import compose, donors
from fontpl import geometry as g
from fontpl.corpus import reference_fonts, select
from fontpl.polish import ALL
from fontpl.profile import FontProfile

TARGETS = {False: "cnosz", True: "CNOSZ"}


def positions(profile: FontProfile) -> dict[str, tuple[float, float]]:
    """Litera bazowa -> (położenie kreski względem top_center, względem środka ramki)."""
    comp = compose.Composer(profile)
    out = {}
    for ch, base in donors.ACUTE_PAIRS_LOWER + donors.ACUTE_PAIRS_UPPER:
        if not (profile.has(ch) and profile.has(base)):
            continue
        src = profile.box(base)
        mark = g.bounds(g.pieces(g.difference(profile.path(ch), profile.path(base)),
                                 lambda b, src=src: b.y0 > src.y1 - src.height * 0.04))
        if mark is None:
            continue
        cx = mark.cx - profile.slant * (mark.cy - src.y1)
        out[base] = ((cx - comp.top_center(base)) / src.width, (cx - src.cx) / src.width)
    return out


def loo_rmse(x: np.ndarray, y: np.ndarray, use_weight: bool) -> tuple[float, float]:
    """Błąd leave-one-out i waga dopasowana na całości."""
    def fit(xs, ys):
        mx, my = np.median(xs), np.median(ys)
        if not use_weight:
            return mx, my, 0.0
        xd, yd = xs - mx, ys - my
        den = (xd * xd).sum()
        return mx, my, float(np.clip((xd * yd).sum() / den, 0, 1.2)) if den else 0.0
    errs = []
    for i in range(len(x)):
        keep = np.arange(len(x)) != i
        mx, my, w = fit(x[keep], y[keep])
        errs.append(my + w * (x[i] - mx) - y[i])
    return float(np.sqrt(np.mean(np.square(errs)))), fit(x, y)[2]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--split", choices=("train", "test", "all"), default="train")
    ap.add_argument("--zapisz", type=Path, help="zapisz moduł z tabelami (fontpl/accent_transfer.py)")
    args = ap.parse_args()
    data = [positions(FontProfile(f)) for f in select(reference_fonts(args.dirs, ALL), args.split)]
    medians = {}
    table = {}
    for upper, targets in TARGETS.items():
        donor_bases = [b for _, b in (donors.ACUTE_PAIRS_UPPER if upper else donors.ACUTE_PAIRS_LOWER)]
        for target in targets:
            for donor in donor_bases:
                if donor == target:
                    continue
                rows = np.array([(d[donor][r], d[target][r]) for d in data
                                 if donor in d and target in d for r in (0, 1)]).reshape(-1, 2, 2)
                if len(rows) < 10:
                    continue
                best = None
                for ri, ref in enumerate(("top", "box")):
                    x, y = rows[:, ri, 0], rows[:, ri, 1]
                    for use_w in (False, True):
                        err, w = loo_rmse(x, y, use_w)
                        if best is None or err < best[0]:
                            best = (err, ref, round(w, 2))
                table[(donor, target)] = best
    for d in data:
        for base, (top, box) in d.items():
            medians.setdefault(base, ([], []))
            medians[base][0].append(top)
            medians[base][1].append(box)
    def table_line(name, idx):
        return (f"{name} = {{\n" + "".join(f'    "{b}": {np.median(v[idx]):.3f},\n'
                                          for b, v in medians.items()) + "}\n")
    lines = [f'"""Przenoszenie kreski z dawcy - tabele wygenerowane przez tools/fit_accent_transfer.py.\n\n'
             f'Dopasowane na {len(data)} krojach (część {args.split}). Nie edytuj ręcznie."""\n\n',
             "# mediany położenia kreski (ułamek szerokości litery) względem top_center i środka ramki\n",
             table_line("ACUTE_TOP", 0), table_line("ACUTE_BOX", 1),
             "# (litera dawcy, litera docelowa): (punkt odniesienia, waga odchylenia dawcy);\n"
             "# w komentarzu błąd leave-one-out w promilach szerokości litery\n",
             "ACUTE_TRANSFER = {\n"]
    for (donor, target), (err, ref, w) in table.items():
        lines.append(f'    ("{donor}", "{target}"): ("{ref}", {w}),  # {err * 1000:.0f}\n')
    lines.append("}\n")
    text = "".join(lines)
    if args.zapisz:
        args.zapisz.write_text(text, "utf-8")
        print(f"zapisano {args.zapisz} ({len(table)} par, {len(data)} krojów)")
    else:
        print(text)

if __name__ == "__main__":
    main()
