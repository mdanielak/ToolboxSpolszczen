"""Dopasowanie modeli rysowanych znaków do prawdziwych krojów (narzędzie deweloperskie).

    python tools/calibrate.py FONT_DIR... --model ogonek|stroke --style sans|serif|italic
                              [--limit 60] [--iters 600]

Bierze fonty, które mają narysowane ą ę Ą Ę (albo ł Ł), wycina z nich znak
(litera ze znakiem minus litera bazowa) i szuka parametrów modelu, dla których
syntetyczny znak najlepiej pokrywa się z prawdziwym (średnie IoU). Wynik
wypisuje jako gotowy do wklejenia ``OgonekModel(...)`` / ``StrokeModel(...)``.
Wymaga scipy (tylko to narzędzie).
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
from fontpl import geometry as g  # noqa: E402
from fontpl import synth  # noqa: E402
from fontpl.corpus import reference_fonts  # noqa: E402
from fontpl.measure import band_iou  # noqa: E402
from fontpl.profile import FontProfile  # noqa: E402

MODELS = {
    # model: (pary, wycinanie znaku, funkcja rysująca, wartości startowe wg stylu)
    "ogonek": ((("ą", "a"), ("ę", "e"), ("Ą", "A"), ("Ę", "E")),
               lambda rest, box: g.pieces(rest, lambda b: b.y0 < box.y0),
               synth.ogonek,
               {"all": synth.OGONEK, "sans": synth.OGONEK, "serif": synth.OGONEK_SERIF,
                "italic": synth.OGONEK_ITALIC}),
    "stroke": ((("ł", "l"), ("Ł", "L")),
               lambda rest, box: rest,
               synth.stroke,
               {"all": synth.STROKE, "sans": synth.STROKE_SANS, "serif": synth.STROKE_SERIF,
                "italic": synth.STROKE_ITALIC}),
}
SKIP_FIELDS = {"merge"}
# Hak ogonka (OgonekModel.hook_*) jest zaimplementowany, ale zmierzony nie
# poprawia wyniku (audyt 5.5), a optymalizator potrafił wykorzystać go jako
# zdegenerowaną plamkę przy kolanie. Nie optymalizujemy go - włączyć można
# ręcznie przez --start.
HOOK_FIELDS = {"hook_len", "hook_rise", "hook_bow", "hook_thick", "hook_tip"}


def _style_of(profile) -> str:
    """Wiaderko modelu: szeryfowość, a pochylenie rozróżnia szeryf.

    Pochylony bezszeryfowy (oblique) to wciąż bezszeryfowy - ogonek rysujemy
    jak w bezszeryfowym i tylko pochylamy. Własny model dostaje pochylony
    szeryfowy (kursywa typograficzna z ogonkiem-hakiem).
    """
    if profile.serif:
        return "italic" if synth.is_italic(profile) else "serif"
    return "sans"


def skip_fields(kind: str, style: str) -> set[str]:
    fields = set(SKIP_FIELDS)
    if kind == "ogonek":
        fields |= HOOK_FIELDS
    return fields


def samples(kind, paths, limit, style="all"):
    pairs, cut, _, _ = MODELS[kind]
    chars = "".join(pc for pc, _ in pairs)
    out = []
    fonts = [(f, FontProfile(f)) for f in reference_fonts(paths, chars)]
    # styl z konturów (pochylenie, szeryfy), nie z nazwy ani z post.italicAngle
    fonts = [(f, p) for f, p in fonts if style == "all" or _style_of(p) == style]
    for font, profile in fonts[:limit]:
        for pc, base in pairs:
            real = cut(g.difference(profile.path(pc), profile.path(base)), profile.box(base))
            if not g.is_empty(real):
                # operand z projektanta jest stały - oczyszczamy go raz, nie tysiąc razy
                out.append((profile, base, g.drop_thin(real)))
    return out


_DATA = []


_KIND = []


def _init(kind, paths, limit, style="all"):
    _KIND.append(kind)
    _DATA.extend(samples(kind, paths, limit, style))


def _score_chunk(args):
    model, part, parts = args
    out = []
    for profile, base, real in _DATA[part::parts]:
        try:
            draw = MODELS[_KIND[0]][2]
            # miara w paśmie: "difference" wobec litery bazowej jest skokowa
            # (patrz fontpl.measure.band_iou) i optymalizowanie jej goni szum
            out.append((base, band_iou(draw(profile, base, model), real)))
        except Exception:
            out.append((base, 0.0))
    return out


def score(model, pool, parts):
    per = {}
    for chunk in pool.map(_score_chunk, [(model, i, parts) for i in range(parts)]):
        for base, value in chunk:
            per.setdefault(base, []).append(value)
    return per


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--model", choices=MODELS, default="ogonek")
    ap.add_argument("--style", choices=("all", "sans", "serif", "italic"), default="all",
                    help="wiaderko: bezszeryfowe / szeryfowe proste / szeryfowe pochylone")
    ap.add_argument("--start", help="punkt startowy: pola modelu jako k=v,k=v")
    ap.add_argument("--limit", type=int, default=60)
    ap.add_argument("--iters", type=int, default=600)
    ap.add_argument("--restarts", type=int, default=2,
                    help="ponowne starty Nelder-Mead z najlepszego punktu (ucieczka z lokalnych minimów)")
    ap.add_argument("--patience", type=int, default=150,
                    help="ile wywołań straty bez poprawy przerywa rundę (0 = bez limitu)")
    ap.add_argument("--strata", choices=("mean", "trimmed", "median"), default="mean",
                    help="co minimalizujemy: średnia, średnia bez najgorszych 20%%, mediana")
    args = ap.parse_args()

    parts = os.cpu_count() or 4
    start = MODELS[args.model][3][args.style]
    if args.start:
        start = dataclasses.replace(start, **{k: float(v) for k, v in
                                              (kv.split("=") for kv in args.start.split(","))})
    fields = [f.name for f in dataclasses.fields(start)
              if f.name not in skip_fields(args.model, args.style)]
    x0 = np.array([getattr(start, f) for f in fields])

    # ProcessPoolExecutor (a nie multiprocessing.Pool): gdy inicjalizacja
    # workera się wywali, pula od razu mówi o błędzie. W Poolu worker ginął
    # i był respawnowany w nieskończoność, a rodzic wisiał do timeoutu.
    with concurrent.futures.ProcessPoolExecutor(
            max_workers=parts, initializer=_init,
            initargs=(args.model, args.dirs, args.limit, args.style)) as pool:

        def build(x):
            return dataclasses.replace(start, **dict(zip(fields, map(float, x), strict=True)))

        def loss(x):
            per = score(build(x), pool, parts)
            values = [v for vs in per.values() for v in vs]
            if args.strata == "median":
                # mediana zamiast średniej: jeden krój z nietypowym ogonkiem
                # nie może przesunąć modelu dla pozostałych (i jest miara,
                # którą raportuje benchmark)
                value = -float(np.median(values))
            elif args.strata == "trimmed":
                # średnia bez najgorszych 20% - gładsza niż mediana, a wciąż odporna
                cut = np.percentile(values, 20)
                value = -float(np.mean([v for v in values if v >= cut]))
            else:
                value = -float(np.mean(values))
            loss.calls = getattr(loss, "calls", 0) + 1
            if loss.calls % 50 == 0:
                print(f"  {loss.calls}: IoU {-value:.4f}", flush=True)
            return value

        class _Stopper:
            """Przerywa rundę, gdy strata przestała się poprawiać.

            Nelder-Mead po Plateau wędruje bez sensu przez setki wywołań - w
            praktyce strata stoi płasko od dwustu wywołania, a runda leci do
            końca limitu. Bez tego kalibracja jednego modelu trwała ~30 minut.
            """

            def __init__(self, patience: int):
                self.patience = patience
                self.best = float("inf")
                self.since = 0

            def __call__(self, xk):
                value = loss(xk)
                if value < self.best - 1e-5:
                    self.best = value
                    self.since = 0
                else:
                    self.since += 1
                    if self.patience and self.since >= self.patience:
                        print(f"  bez poprawy od {self.since} wywołań - koniec rundy", flush=True)
                        raise StopIteration

        print(f"start IoU {-loss(x0):.3f}", flush=True)
        x = x0
        for _ in range(args.restarts + 1):
            res = minimize(loss, x, method="Nelder-Mead",
                           callback=_Stopper(args.patience),
                           options={"maxiter": args.iters, "xatol": 1e-3, "fatol": 1e-4, "adaptive": True})
            x = res.x
            print(f"runda: IoU {-res.fun:.4f}", flush=True)
        best = build(x)
        for base, values in score(best, pool, parts).items():
            print(f"  {base}: IoU {np.mean(values):.3f} (min {np.min(values):.3f})")
        print(f"koniec IoU {-res.fun:.3f}")
        body = ", ".join(f"{f}={getattr(best, f):.3f}" for f in fields)
        print(f"{type(best).__name__}({body})")


if __name__ == "__main__":
    main()
