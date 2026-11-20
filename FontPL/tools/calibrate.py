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
import multiprocessing
import os
import dataclasses
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fontpl import geometry as g  # noqa: E402
from fontpl import synth  # noqa: E402
from fontpl.corpus import reference_fonts  # noqa: E402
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


def _style_of(profile) -> str:
    if synth.is_italic(profile):
        return "italic"
    return "serif" if profile.serif else "sans"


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
                out.append((profile, base, real))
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
            made = g.difference(draw(profile, base, model), profile.path(base))
            out.append((base, g.iou(made, real)))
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
                    help="tylko kroje proste bez szeryfów / proste z szeryfami / pochyłe")
    ap.add_argument("--start", help="punkt startowy: pola modelu jako k=v,k=v")
    ap.add_argument("--limit", type=int, default=60)
    ap.add_argument("--iters", type=int, default=600)
    ap.add_argument("--restarts", type=int, default=2,
                    help="ponowne starty Nelder-Mead z najlepszego punktu (ucieczka z lokalnych minimów)")
    args = ap.parse_args()

    parts = os.cpu_count() or 4
    pool = multiprocessing.Pool(parts, _init, (args.model, args.dirs, args.limit, args.style))
    start = MODELS[args.model][3][args.style]
    if args.start:
        start = dataclasses.replace(start, **{k: float(v) for k, v in
                                              (kv.split("=") for kv in args.start.split(","))})
    fields = [f.name for f in dataclasses.fields(start) if f.name not in SKIP_FIELDS]
    x0 = np.array([getattr(start, f) for f in fields])

    def build(x):
        return dataclasses.replace(start, **dict(zip(fields, map(float, x), strict=True)))

    def loss(x):
        per = score(build(x), pool, parts)
        value = -float(np.mean([v for vs in per.values() for v in vs]))
        loss.calls = getattr(loss, "calls", 0) + 1
        if loss.calls % 50 == 0:
            print(f"  {loss.calls}: IoU {-value:.4f}", flush=True)
        return value

    print(f"start IoU {-loss(x0):.3f}", flush=True)
    x = x0
    for _ in range(args.restarts + 1):
        res = minimize(loss, x, method="Nelder-Mead",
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
