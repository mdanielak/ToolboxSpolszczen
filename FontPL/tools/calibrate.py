"""Dopasowanie modeli rysowanych znaków do prawdziwych krojów (narzędzie deweloperskie).

    python tools/calibrate.py FONT_DIR... --model ogonek|stroke --style sans|serif|italic
                              [--split train] [--limit 60] [--iters 600]

Bierze fonty, które mają narysowane ą ę Ą Ę (albo ł Ł), i szuka parametrów
modelu, dla których syntetyczny znak najlepiej pokrywa się z prawdziwym.
Miara: ``fontpl.measure.MarkTarget`` - IoU znaku liczone na pokryciu siatki
(``(litera bazowa + znak) - litera bazowa`` po obu stronach), ciągłe wobec
parametrów i bez geometrii boolowskiej. Domyślnie kalibrujemy tylko na
części ``train`` korpusu (``fontpl.corpus.HOLDOUT`` zostaje na sprawdzian).
Wynik wypisuje jako gotowy do wklejenia ``OgonekModel(...)`` /
``StrokeModel(...)``. Wymaga scipy (tylko to narzędzie).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import dataclasses
import os
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fontpl import coverage as cov
from fontpl import synth
from fontpl.corpus import reference_fonts, select
from fontpl.measure import MarkTarget
from fontpl.profile import FontProfile

MODELS = {
    # model: (pary, funkcja rysująca, wartości startowe wg stylu)
    "ogonek": ((("ą", "a"), ("ę", "e"), ("Ą", "A"), ("Ę", "E")),
               synth.ogonek,
               {"all": synth.OGONEK, "sans": synth.OGONEK, "serif": synth.OGONEK_SERIF,
                "italic": synth.OGONEK_ITALIC}),
    "stroke": ((("ł", "l"), ("Ł", "L")),
               synth.stroke,
               {"all": synth.STROKE, "sans": synth.STROKE_SANS, "serif": synth.STROKE_SERIF,
                "italic": synth.STROKE_ITALIC}),
}
SKIP_FIELDS = {"merge"}


def skip_fields(kind: str) -> set[str]:
    return set(SKIP_FIELDS)


def samples(kind, paths, limit, style="all", split="train"):
    """(profil, litera bazowa, cel) dla każdej pary w każdym pasującym kroju."""
    pairs = MODELS[kind][0]
    chars = "".join(pc for pc, _ in pairs)
    out = []
    fonts = [(f, FontProfile(f)) for f in select(reference_fonts(paths, chars), split)]
    # styl z konturów (pochylenie, szeryfy), nie z nazwy ani z post.italicAngle
    fonts = [(f, p) for f, p in fonts if style == "all" or synth.style_bucket(p) == style]
    for font, profile in fonts[:limit]:
        glyphs = font.getGlyphSet()
        for pc, base in pairs:
            real = cov.glyph_edges(glyphs, profile.glyph_name(pc))
            base_edges = cov.glyph_edges(glyphs, profile.glyph_name(base))
            out.append((profile, base, MarkTarget(real, base_edges, profile.upm)))
    return out


_DATA = []
_KIND = []


def _init(kind, paths, limit, style, split):
    _KIND.append(kind)
    _DATA.extend(samples(kind, paths, limit, style, split))


def _score_chunk(args):
    model, part, parts = args
    draw = MODELS[_KIND[0]][1]
    out = []
    for profile, base, target in _DATA[part::parts]:
        try:
            out.append((base, target.score(draw(profile, base, model)), None))
        except Exception as exc:  # liczymy błędy, nie chowamy ich
            out.append((base, 0.0, f"{type(exc).__name__}: {exc}"))
    return out


def score(model, pool, parts):
    per, errors = {}, []
    for chunk in pool.map(_score_chunk, [(model, i, parts) for i in range(parts)]):
        for base, value, error in chunk:
            per.setdefault(base, []).append(value)
            if error:
                errors.append(error)
    return per, errors


def aggregate(values, how: str) -> float:
    if how == "median":
        # mediana: jeden krój z nietypowym ogonkiem nie przesunie modelu
        return float(np.median(values))
    if how == "trimmed":
        # średnia bez najgorszych 20% - gładsza niż mediana, a wciąż odporna
        cut = np.percentile(values, 20)
        return float(np.mean([v for v in values if v >= cut]))
    return float(np.mean(values))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--model", choices=MODELS, default="ogonek")
    ap.add_argument("--style", choices=("all", "sans", "serif", "italic"), default="all",
                    help="wiaderko: bezszeryfowe / szeryfowe proste / szeryfowe pochylone")
    ap.add_argument("--split", choices=("train", "test", "all"), default="train",
                    help="część korpusu (domyślnie train - sprawdzian zostaje nietknięty)")
    ap.add_argument("--start", help="punkt startowy: pola modelu jako k=v,k=v")
    ap.add_argument("--limit", type=int, default=60)
    ap.add_argument("--iters", type=int, default=600)
    ap.add_argument("--restarts", type=int, default=2,
                    help="ponowne starty Nelder-Mead z najlepszego punktu (ucieczka z lokalnych minimów)")
    ap.add_argument("--patience", type=int, default=150,
                    help="ile iteracji bez poprawy przerywa rundę (0 = bez limitu)")
    ap.add_argument("--strata", choices=("mean", "trimmed", "median"), default="mean",
                    help="co maksymalizujemy: średnia, średnia bez najgorszych 20%%, mediana")
    ap.add_argument("--eval", action="store_true",
                    help="tylko policz wynik punktu startowego (bez optymalizacji)")
    args = ap.parse_args()

    parts = os.cpu_count() or 4
    start = MODELS[args.model][2][args.style]
    if args.start:
        start = dataclasses.replace(start, **{k: float(v) for k, v in
                                              (kv.split("=") for kv in args.start.split(","))})
    fields = [f.name for f in dataclasses.fields(start) if f.name not in skip_fields(args.model)]
    x0 = np.array([getattr(start, f) for f in fields])

    # ProcessPoolExecutor (a nie multiprocessing.Pool): gdy inicjalizacja
    # workera się wywali, pula od razu mówi o błędzie. W Poolu worker ginął
    # i był respawnowany w nieskończoność, a rodzic wisiał do timeoutu.
    with concurrent.futures.ProcessPoolExecutor(
            max_workers=parts, initializer=_init,
            initargs=(args.model, args.dirs, args.limit, args.style, args.split)) as pool:

        def build(x):
            return dataclasses.replace(start, **dict(zip(fields, map(float, x), strict=True)))

        memo: dict[bytes, float] = {}
        state = {"calls": 0, "errors": 0}

        def loss(x):
            key = np.asarray(x, dtype=float).tobytes()
            if key in memo:  # callback pyta o punkt, który Nelder-Mead już policzył
                return memo[key]
            per, errors = score(build(x), pool, parts)
            if errors and not state["errors"]:
                print(f"  ! błąd rysowania ({len(errors)}x), np. {errors[0]}", flush=True)
            state["errors"] += len(errors)
            value = -aggregate([v for vs in per.values() for v in vs], args.strata)
            state["calls"] += 1
            if state["calls"] % 50 == 0:
                print(f"  {state['calls']}: IoU {-value:.4f}", flush=True)
            memo[key] = value
            return value

        class _Stopper:
            """Przerywa rundę, gdy strata przestała się poprawiać.

            Nelder-Mead po plateau wędruje bez sensu przez setki wywołań.
            Wartość bierzemy z pamięci ``loss`` - bez drugiego przeliczenia
            całego korpusu w każdej iteracji.
            """

            def __init__(self, patience: int):
                self.patience = patience
                self.best = float("inf")
                self.since = 0

            def __call__(self, xk):
                value = loss(xk)
                if value < self.best - 1e-4:
                    self.best = value
                    self.since = 0
                else:
                    self.since += 1
                    if self.patience and self.since >= self.patience:
                        print(f"  bez poprawy od {self.since} iteracji - koniec rundy", flush=True)
                        raise StopIteration

        n = len(score(start, pool, parts)[0].get(MODELS[args.model][0][0][1], []))
        print(f"{args.model}/{args.style}/{args.split}: {n} krojów; start IoU {-loss(x0):.4f}",
              flush=True)
        x, fun = x0, loss(x0)
        if not args.eval:
            for _ in range(args.restarts + 1):
                res = minimize(loss, x, method="Nelder-Mead", callback=_Stopper(args.patience),
                               options={"maxiter": args.iters, "xatol": 1e-3, "fatol": 1e-4,
                                        "adaptive": True})
                if res.fun < fun:
                    x, fun = res.x, res.fun
                print(f"runda: IoU {-res.fun:.4f}", flush=True)
        best = build(x)
        per, errors = score(best, pool, parts)
        for base, values in per.items():
            print(f"  {base}: IoU {np.mean(values):.3f} (mediana {np.median(values):.3f}, "
                  f"min {np.min(values):.3f})")
        print(f"koniec IoU {-fun:.4f}; wywołań {state['calls']}, błędów {state['errors']}")
        body = ", ".join(f"{f}={getattr(best, f):.3f}" for f in fields)
        print(f"{type(best).__name__}({body})")


if __name__ == "__main__":
    main()
