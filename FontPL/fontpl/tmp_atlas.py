"""Statyczny atlas TextMeshPro: nowe glify w istniejącym font assecie (bez Unity).

Moduł operuje na **typetree** font assetu TMP (słownik z ``m_GlyphTable``,
``m_CharacterTable``, ``m_UsedGlyphRects``, ``m_FreeGlyphRects``,
``m_FontFeatureTable``…) i na obrazie atlasu (tablica numpy, wiersz 0 = góra,
jak w PIL). Odczyt i zapis plików Unity robi ``fontpl.unity_tmp``; tu jest
cała logika, którą da się przetestować bez gry:

* kafelki glifów w konwencji TMP - prostokąt glifu = rozmiar bitmapy FreeType
  w punkcie próbkowania, wokół margines ``m_AtlasPadding``, SDF z rozpiętością
  równą marginesowi (``spread`` można podać), metryki w pikselach z dokładnością
  1/64 (26.6 jak FreeType),
* pakowanie w wolne prostokąty atlasu (najlepsze dopasowanie), a gdy brak
  miejsca - podwojenie wysokości atlasu (stare glify zachowują współrzędne),
* wpisy ``m_GlyphTable``/``m_CharacterTable``, dziedziczenie par kerningu po
  literze bazowej, porządek tabel jak w TMP.

Współrzędne prostokątów TMP liczone są od LEWEGO DOLNEGO rogu tekstury.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass, field

import numpy as np
from fontTools.ttLib import TTFont

from . import coverage as cov
from .polish import BY_CHAR
from .render import sdf

# GlyphRenderMode z TextCore. Pole odległości: SDF, SDF8, SDF16, SDF32, SDFAA, SDFAA_HINTED.
# Bez pola: RASTER 4118, RASTER_HINTED 4122, SMOOTH 4117, SMOOTH_HINTED 4121.
SDF_MODES = {4134, 8230, 16422, 32806, 4165, 4169}
HINTED_MODES = {4121, 4122, 4169}   # SMOOTH_HINTED, RASTER_HINTED, SDFAA_HINTED
# klasyczne SDF (SDF, SDF8, SDF16, SDF32): ramka glifu z zaokrąglonych krawędzi, nie floor/ceil
ROUNDED_MODES = {4134, 8230, 16422, 32806}
SUPERSAMPLE = 8
SUPERSAMPLE_BUDGET = 192   # docelowy rozmiar kafelka w nadpróbkowanych pikselach


@dataclass
class Tile:
    char: str
    image: np.ndarray            # (rect_h + 2*pad, rect_w + 2*pad), uint8, wiersz 0 = góra
    rect_w: int
    rect_h: int
    metrics: dict                # m_Width, m_Height, m_HorizontalBearingX/Y, m_HorizontalAdvance
    font_gid: int = 0            # indeks glifu w foncie źródłowym


@dataclass
class PatchReport:
    added: list[str] = field(default_factory=list)
    skipped: list[tuple[str, str]] = field(default_factory=list)  # (znak, powód)
    kerning_pairs: int = 0
    grown_to: tuple[int, int] | None = None
    sources: dict[str, str] = field(default_factory=dict)  # znak -> skąd (tryb z atlasu)


def _q64(value: float) -> float:
    """Zaokrąglenie do 1/64 piksela - tak zapisuje metryki FreeType/TMP."""
    return round(value * 64) / 64


def render_tiles(font: TTFont, chars: str, point_size: float, padding: int,
                 render_mode: int = 4165, spread: float | None = None) -> list[Tile]:
    """Kafelki glifów do atlasu TMP o danym punkcie próbkowania i marginesie.

    Znaki, których font nie ma, są pomijane (zwracane kafelki ich nie zawierają).
    """
    glyph_set = font.getGlyphSet()
    cmap = font.getBestCmap() or {}
    upm = font["head"].unitsPerEm
    px = point_size / upm                       # piksele na jednostkę fontu
    use_sdf = render_mode in SDF_MODES
    hinted = render_mode in HINTED_MODES
    # rozpiętość pola = margines + 1: tak generuje TMP (zmierzone na atlasach z gry:
    # błąd 2,6/255 na piksel wobec 4,2/255 przy rozpiętości = margines)
    spread = float(spread if spread is not None else padding + 1)
    tiles = []
    for char in dict.fromkeys(chars):
        name = cmap.get(ord(char))
        if name is None or name not in glyph_set:
            continue
        edges = cov.glyph_edges(glyph_set, name)
        box = cov.edges_box(edges)
        advance = font["hmtx"][name][0] * px
        if box is None:
            continue
        x0, y0, x1, y1 = box
        # bitmapa FreeType: siatka pikseli wyrównana do początku (pióro w 0,0).
        # Z hintingiem FreeType przyciąga pion do siatki - przybliżamy to
        # zaokrągleniem (zgodne z TMP co do piksela poza pojedynczymi laskami).
        if render_mode in ROUNDED_MODES:  # klasyczne SDF: krawędzie ramki zaokrąglone
            bx0, bx1 = np.round(x0 * px), np.round(x1 * px)
        else:
            bx0, bx1 = np.floor(x0 * px), np.ceil(x1 * px)
        if hinted or render_mode in ROUNDED_MODES:
            by0, by1 = np.round(y0 * px), np.round(y1 * px)
        else:
            by0, by1 = np.floor(y0 * px), np.ceil(y1 * px)
        rect_w, rect_h = max(1, int(bx1 - bx0)), max(1, int(by1 - by0))
        # nadpróbkowanie: drobne glify dokładniej, duże taniej (pole odległości to O(N² · spread))
        s = int(np.clip(round(SUPERSAMPLE_BUDGET / max(rect_w, rect_h, 1)), 2, SUPERSAMPLE))
        step = 1 / (px * s)
        grid = cov.Grid(bx0 / px - padding / px, by0 / px - padding / px, step,
                        (rect_w + 2 * padding) * s, (rect_h + 2 * padding) * s)
        cover = cov.coverage(edges, grid)[::-1]  # wiersz 0 = góra
        if use_sdf:
            field_ = sdf(cover, spread * s)
            # próbkujemy środki pikseli docelowych
            ys = np.arange(rect_h + 2 * padding) * s + s // 2
            xs = np.arange(rect_w + 2 * padding) * s + s // 2
            pixels = field_[np.ix_(ys, xs)]
        else:
            pixels = cover.reshape(rect_h + 2 * padding, s, rect_w + 2 * padding, s).mean(axis=(1, 3))
        if hinted:  # TMP zapisuje wtedy metryki całkowite = ramka bitmapy
            metrics = {"m_Width": float(rect_w), "m_Height": float(rect_h),
                       "m_HorizontalBearingX": float(bx0), "m_HorizontalBearingY": float(by1),
                       "m_HorizontalAdvance": float(round(advance))}
        else:
            metrics = {"m_Width": _q64((x1 - x0) * px), "m_Height": _q64((y1 - y0) * px),
                       "m_HorizontalBearingX": _q64(x0 * px), "m_HorizontalBearingY": _q64(y1 * px),
                       "m_HorizontalAdvance": _q64(advance)}
        tiles.append(Tile(char, (pixels * 255).round().astype(np.uint8), rect_w, rect_h, metrics,
                          font.getGlyphID(name)))
    return tiles


# --- pakowanie ------------------------------------------------------------------

def _rect(x, y, w, h) -> dict:
    return {"m_X": int(x), "m_Y": int(y), "m_Width": int(w), "m_Height": int(h)}


def _intersects(a: dict, b: dict) -> bool:
    return (a["m_X"] < b["m_X"] + b["m_Width"] and b["m_X"] < a["m_X"] + a["m_Width"]
            and a["m_Y"] < b["m_Y"] + b["m_Height"] and b["m_Y"] < a["m_Y"] + a["m_Height"])


def _contains(outer: dict, inner: dict) -> bool:
    return (inner["m_X"] >= outer["m_X"] and inner["m_Y"] >= outer["m_Y"]
            and inner["m_X"] + inner["m_Width"] <= outer["m_X"] + outer["m_Width"]
            and inner["m_Y"] + inner["m_Height"] <= outer["m_Y"] + outer["m_Height"])


def split_free(free: list[dict], used: dict) -> list[dict]:
    """Maksymalne wolne prostokąty po zajęciu ``used`` (MaxRects, jak w TMP)."""
    out = []
    for f in free:
        if not _intersects(f, used):
            out.append(f)
            continue
        fx1, fy1 = f["m_X"] + f["m_Width"], f["m_Y"] + f["m_Height"]
        ux1, uy1 = used["m_X"] + used["m_Width"], used["m_Y"] + used["m_Height"]
        if used["m_X"] > f["m_X"]:
            out.append(_rect(f["m_X"], f["m_Y"], used["m_X"] - f["m_X"], f["m_Height"]))
        if ux1 < fx1:
            out.append(_rect(ux1, f["m_Y"], fx1 - ux1, f["m_Height"]))
        if used["m_Y"] > f["m_Y"]:
            out.append(_rect(f["m_X"], f["m_Y"], f["m_Width"], used["m_Y"] - f["m_Y"]))
        if uy1 < fy1:
            out.append(_rect(f["m_X"], uy1, f["m_Width"], fy1 - uy1))
    out = [r for r in out if r["m_Width"] > 0 and r["m_Height"] > 0]
    return [r for i, r in enumerate(out)
            if not any(j != i and _contains(o, r) and (o != r or j < i) for j, o in enumerate(out))]


def _place(free: list[dict], w: int, h: int) -> dict | None:
    """Najlepsze dopasowanie krótszego boku (BSSF); ``None`` = brak miejsca."""
    best, best_key = None, None
    for f in free:
        if f["m_Width"] >= w and f["m_Height"] >= h:
            key = (min(f["m_Width"] - w, f["m_Height"] - h), max(f["m_Width"] - w, f["m_Height"] - h))
            if best_key is None or key < best_key:
                best, best_key = _rect(f["m_X"], f["m_Y"], w, h), key
    return best


def _clear_area(atlas: np.ndarray, box: dict) -> bool:
    h = atlas.shape[0]
    top = h - (box["m_Y"] + box["m_Height"])
    region = atlas[top:top + box["m_Height"], box["m_X"]:box["m_X"] + box["m_Width"]]
    return not region.any()


def _blit(atlas: np.ndarray, box: dict, image: np.ndarray) -> None:
    h = atlas.shape[0]
    top = h - (box["m_Y"] + box["m_Height"])
    atlas[top:top + image.shape[0], box["m_X"]:box["m_X"] + image.shape[1]] = image


def _grow(t: dict, atlas: np.ndarray) -> np.ndarray:
    """Podwaja wysokość atlasu; dotychczasowe glify zostają w tych samych współrzędnych."""
    old_h, w = atlas.shape
    bigger = np.zeros((old_h * 2, w), dtype=atlas.dtype)
    bigger[old_h:] = atlas                      # dół tekstury (Y od 0) bez zmian
    t["m_FreeGlyphRects"] = list(t.get("m_FreeGlyphRects") or []) + [_rect(0, old_h, w, old_h)]
    t["m_AtlasHeight"] = old_h * 2
    if isinstance(t.get("m_CreationSettings"), dict) and "atlasHeight" in t["m_CreationSettings"]:
        t["m_CreationSettings"]["atlasHeight"] = old_h * 2
    return bigger


# --- wpisy ------------------------------------------------------------------------

def _inherit_kerning(t: dict, new_from_base: dict[int, int]) -> int:
    fft = t.get("m_FontFeatureTable") or {}
    records = fft.get("m_GlyphPairAdjustmentRecords")
    if not records or not new_from_base:
        return 0
    by_base: dict[int, list[int]] = {}
    for new, base in new_from_base.items():
        by_base.setdefault(base, []).append(new)
    seen = {(r["m_FirstAdjustmentRecord"]["m_GlyphIndex"], r["m_SecondAdjustmentRecord"]["m_GlyphIndex"])
            for r in records}
    added = 0
    for r in list(records):
        first = r["m_FirstAdjustmentRecord"]["m_GlyphIndex"]
        second = r["m_SecondAdjustmentRecord"]["m_GlyphIndex"]
        for a in [first] + by_base.get(first, []):
            for b in [second] + by_base.get(second, []):
                if (a, b) in seen:
                    continue
                seen.add((a, b))
                clone = copy.deepcopy(r)
                clone["m_FirstAdjustmentRecord"]["m_GlyphIndex"] = a
                clone["m_SecondAdjustmentRecord"]["m_GlyphIndex"] = b
                records.append(clone)
                added += 1
    return added


def characters(t: dict) -> dict[int, int]:
    """Kod znaku -> indeks glifu."""
    return {c["m_Unicode"]: c["m_GlyphIndex"] for c in t.get("m_CharacterTable") or []}


def patch(t: dict, atlas: np.ndarray, tiles: list[Tile], replace: bool = False,
          gid_from_font: bool = False, allow_grow: bool = True) -> tuple[np.ndarray, PatchReport]:
    """Wstawia kafelki do atlasu i tabel font assetu. Zwraca (nowy atlas, raport).

    ``t`` jest modyfikowany w miejscu. ``gid_from_font`` - indeks glifu z fontu
    źródłowego (dla assetów dynamicznych z tym samym fontem); domyślnie kolejne
    wolne indeksy.
    """
    report = PatchReport()
    pad = int(t["m_AtlasPadding"])
    atlas = atlas.copy()
    if atlas.shape != (int(t["m_AtlasHeight"]), int(t["m_AtlasWidth"])):
        raise ValueError(f"atlas {atlas.shape[::-1]} nie zgadza się z assetem "
                         f"{t['m_AtlasWidth']}x{t['m_AtlasHeight']}")
    t.setdefault("m_UsedGlyphRects", [])
    t["m_FreeGlyphRects"] = [r for r in (t.get("m_FreeGlyphRects") or [])
                             if r["m_Width"] > 0 and r["m_Height"] > 0]
    chars = characters(t)
    glyphs = {g["m_Index"]: g for g in t["m_GlyphTable"]}
    next_gid = max(glyphs, default=0) + 1
    new_from_base: dict[int, int] = {}
    for tile in sorted(tiles, key=lambda tl: -(tl.rect_h + 2 * pad) * (tl.rect_w + 2 * pad)):
        code = ord(tile.char)
        if code in chars and not replace:
            report.skipped.append((tile.char, "asset już ma ten znak"))
            continue
        w, h = tile.rect_w + 2 * pad, tile.rect_h + 2 * pad
        box = _place(t["m_FreeGlyphRects"], w, h)
        while box is None or not _clear_area(atlas, box):
            if box is not None:  # wolny prostokąt, ale z tuszem - nie ufamy mu
                t["m_FreeGlyphRects"] = split_free(t["m_FreeGlyphRects"], box)
            elif not allow_grow or atlas.shape[0] >= 8192:
                raise ValueError(f"brak miejsca w atlasie na „{tile.char}”")
            else:
                atlas = _grow(t, atlas)
                report.grown_to = (atlas.shape[1], atlas.shape[0])
            box = _place(t["m_FreeGlyphRects"], w, h)
        _blit(atlas, box, tile.image)
        t["m_UsedGlyphRects"].append(box)
        t["m_FreeGlyphRects"] = split_free(t["m_FreeGlyphRects"], box)
        if gid_from_font and tile.font_gid and tile.font_gid not in glyphs:
            gid = tile.font_gid
        else:
            gid = next_gid
        next_gid = max(next_gid, gid) + 1
        glyph = {"m_Index": gid, "m_Metrics": dict(tile.metrics),
                 "m_GlyphRect": _rect(box["m_X"] + pad, box["m_Y"] + pad, tile.rect_w, tile.rect_h),
                 "m_Scale": 1.0, "m_AtlasIndex": 0}
        if t["m_GlyphTable"] and "m_ClassDefinitionType" in t["m_GlyphTable"][0]:
            glyph["m_ClassDefinitionType"] = 0
        if code in chars and replace:
            t["m_CharacterTable"] = [c for c in t["m_CharacterTable"] if c["m_Unicode"] != code]
        t["m_GlyphTable"].append(glyph)
        glyphs[gid] = glyph
        t["m_CharacterTable"].append({"m_ElementType": 1, "m_Unicode": code, "m_GlyphIndex": gid,
                                      "m_Scale": 1.0})
        chars[code] = gid
        letter = BY_CHAR.get(tile.char)
        if letter and ord(letter.base) in chars:
            new_from_base[gid] = chars[ord(letter.base)]
        report.added.append(tile.char)
    report.kerning_pairs = _inherit_kerning(t, new_from_base)
    t["m_GlyphTable"].sort(key=lambda g: g["m_Index"])
    t["m_CharacterTable"].sort(key=lambda c: c["m_Unicode"])
    return atlas, report


# --- podgląd z samego atlasu ----------------------------------------------------------

def render_text(t: dict, atlas: np.ndarray, text: str, scale: float = 1.0,
                render_mode: int | None = None) -> np.ndarray:
    """Napis złożony z kafelków atlasu - to, co pokaże TMP (bez efektów materiału).

    Wynik: obraz w skali szarości (0 = tło, 255 = tusz), wiersz 0 = góra.
    Znak spoza assetu rysuje się jako pusta ramka.
    """
    mode = render_mode if render_mode is not None else int(t.get("m_AtlasRenderMode", 4165))
    pad = int(t["m_AtlasPadding"])
    face = t.get("m_FaceInfo") or {}
    ascent = float(face.get("m_AscentLine", t["m_AtlasHeight"] * 0.1))
    descent = float(face.get("m_DescentLine", -ascent * 0.3))
    chars = characters(t)
    glyphs = {g["m_Index"]: g for g in t["m_GlyphTable"]}
    k = scale
    width = int(sum(glyphs[chars[ord(c)]]["m_Metrics"]["m_HorizontalAdvance"] if ord(c) in chars
                    else ascent * 0.6 for c in text) * k) + 4 * pad + 8
    height = int((ascent - descent) * k) + 8
    out = np.zeros((height, width), dtype=np.float32)
    base = 4 + ascent * k
    pen = 4.0
    H = atlas.shape[0]
    from PIL import Image
    for c in text:
        gid = chars.get(ord(c))
        if gid is None:
            w = ascent * 0.6 * k
            x0, x1 = int(pen + 1), int(pen + w - 1)
            y0, y1 = int(base - ascent * 0.7 * k), int(base)
            out[y0:y1, [x0, x1]] = 1
            out[[y0, y1 - 1], x0:x1] = 1
            pen += w
            continue
        g = glyphs[gid]
        m, r = g["m_Metrics"], g["m_GlyphRect"]
        if r["m_Width"] and r["m_Height"]:
            top = H - (r["m_Y"] + r["m_Height"] + pad)
            tile = atlas[max(top, 0):top + r["m_Height"] + 2 * pad, r["m_X"] - pad:r["m_X"] + r["m_Width"] + pad]
            # kafelek z marginesem skalujemy do metryk (jak quad TMP), z tym samym marginesem
            tw = max(1, int(round((m["m_Width"] + 2 * pad * m["m_Width"] / r["m_Width"]) * k)))
            th = max(1, int(round((m["m_Height"] + 2 * pad * m["m_Height"] / r["m_Height"]) * k)))
            img = np.asarray(Image.fromarray(tile).resize((tw, th), Image.BILINEAR), dtype=np.float32) / 255
            if mode in SDF_MODES:
                img = np.clip((img - 0.5) * 8 + 0.5, 0, 1)  # krawędź SDF na 0,5
            x = int(round(pen + (m["m_HorizontalBearingX"] - pad * m["m_Width"] / r["m_Width"]) * k))
            y = int(round(base - (m["m_HorizontalBearingY"] + pad * m["m_Height"] / r["m_Height"]) * k))
            ys, xs = slice(max(y, 0), min(y + th, height)), slice(max(x, 0), min(x + tw, width))
            out[ys, xs] = np.maximum(out[ys, xs], img[ys.start - y:ys.stop - y, xs.start - x:xs.stop - x])
        pen += m["m_HorizontalAdvance"] * k
    return (out * 255).astype(np.uint8)


# --- litery bez fontu źródłowego: kompozycja w atlasie --------------------------------

RECONSTRUCT = 4   # rozdzielczość odtwarzanych konturów: jednostek fontu na piksel atlasu


def _frame_left_top(metrics: dict, render_mode: int) -> tuple[int, int]:
    """Lewa i górna krawędź bitmapy glifu (px, pióro w 0,0) - ta sama reguła co render_tiles."""
    bx, by = metrics["m_HorizontalBearingX"], metrics["m_HorizontalBearingY"]
    left = round(bx) if render_mode in ROUNDED_MODES else int(np.floor(bx))
    top = round(by) if (render_mode in HINTED_MODES or render_mode in ROUNDED_MODES) else int(np.ceil(by))
    return left, top


def glyph_tile(t: dict, atlas: np.ndarray, glyph: dict) -> np.ndarray:
    """Kafelek glifu z atlasu razem z marginesem (wiersz 0 = góra)."""
    pad = int(t["m_AtlasPadding"])
    r = glyph["m_GlyphRect"]
    top = atlas.shape[0] - (r["m_Y"] + r["m_Height"] + pad)
    out = np.zeros((r["m_Height"] + 2 * pad, r["m_Width"] + 2 * pad), dtype=np.uint8)
    src = atlas[max(top, 0):top + out.shape[0], max(r["m_X"] - pad, 0):r["m_X"] + r["m_Width"] + pad]
    out[:src.shape[0], :src.shape[1]] = src
    return out


def reconstruct_font(t: dict, atlas: np.ndarray, scale: int = RECONSTRUCT) -> TTFont:
    """Font odtworzony z kafelków atlasu - tylko do pomiarów kroju przez FontPL.

    Kontur to granica 0,5 pola odległości w ``scale``-krotnym powiększeniu
    (schodki 1/``scale`` piksela). Nie trafia do gry: służy do zmierzenia laski,
    wysokości x, szeryfów i dawców znaków, żeby FontPL mógł dobrać znak.
    """
    import pathops
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from PIL import Image

    from . import geometry as g

    pad = int(t["m_AtlasPadding"])
    mode = int(t.get("m_AtlasRenderMode", 4165))
    face = t.get("m_FaceInfo") or {}
    glyphs = {gl["m_Index"]: gl for gl in t["m_GlyphTable"]}
    order, cmap, outlines, metrics = [".notdef"], {}, {".notdef": pathops.Path()}, {".notdef": (0, 0)}
    for code, gid in sorted(characters(t).items()):
        glyph = glyphs.get(gid)
        if glyph is None or code < 32:
            continue
        name = f"uni{code:04X}"
        m, r = glyph["m_Metrics"], glyph["m_GlyphRect"]
        path = pathops.Path()
        if r["m_Width"] and r["m_Height"]:
            tile = glyph_tile(t, atlas, glyph)
            big = np.asarray(Image.fromarray(tile).resize((tile.shape[1] * scale, tile.shape[0] * scale),
                                                          Image.BICUBIC)) >= 128
            left, top = _frame_left_top(m, mode)
            x_origin, y_origin = (left - pad) * scale, (top + pad) * scale
            builder = pathops.OpBuilder(fix_winding=True, keep_starting_points=False)
            for row in range(big.shape[0]):
                cols = np.flatnonzero(np.diff(np.r_[0, big[row].astype(np.int8), 0]))
                for c0, c1 in zip(cols[::2], cols[1::2], strict=True):
                    y = y_origin - row - 1
                    builder.add(g.rect(x_origin + c0, y, x_origin + c1, y + 1), pathops.PathOp.UNION)
            path = builder.resolve()
        order.append(name)
        cmap[code] = name
        outlines[name] = path
        metrics[name] = (round(m["m_HorizontalAdvance"] * scale), round(path.bounds[0]) if not g.is_empty(path) else 0)
    upm = int(min(max(round(float(face.get("m_PointSize", 32)) * scale), 16), 16384))
    fb = FontBuilder(upm, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    pens = {}
    for name in order:
        pen = TTGlyphPen(None)
        outlines[name].draw(pen)
        pens[name] = pen.glyph()
    fb.setupGlyf(pens)
    fb.setupHorizontalMetrics(metrics)
    ascent = round(float(face.get("m_AscentLine", upm / scale * 0.8)) * scale)
    descent = round(float(face.get("m_DescentLine", -upm / scale * 0.2)) * scale)
    fb.setupHorizontalHeader(ascent=ascent, descent=descent)
    fb.setupNameTable({"familyName": str(face.get("m_FamilyName") or t.get("m_Name", "Atlas")),
                       "styleName": str(face.get("m_StyleName") or "Regular")})
    fb.setupOS2(sTypoAscender=ascent, sTypoDescender=descent, usWinAscent=ascent, usWinDescent=-descent)
    fb.setupPost()
    return fb.font


def tiles_from_atlas(t: dict, atlas: np.ndarray, chars: str, spread: float | None = None,
                     scale: int = RECONSTRUCT) -> tuple[list[Tile], dict[str, str]]:
    """Kafelki brakujących liter złożone w atlasie: baza z atlasu + znak z FontPL.

    Litera bazowa zostaje piksel w piksel taka, jak w atlasie gry; dorysowany jest
    tylko znak (kreska, kropka, ogonek, kreska ł), dobrany przez FontPL do kroju
    odtworzonego z atlasu (kreski i kropki najchętniej z dawców: ó, é, kropka nad i).
    Zwraca (kafelki, {znak: skąd znak}).
    """
    from . import donors
    from .compose import Composer
    from .inspect import report as font_report
    from .polish import parse_chars
    from .profile import FontProfile

    pad = int(t["m_AtlasPadding"])
    mode = int(t.get("m_AtlasRenderMode", 4165))
    spread = float(spread if spread is not None else pad + 1)
    font = reconstruct_font(t, atlas, scale)
    profile = FontProfile(font)
    have = characters(t)
    glyphs = {gl["m_Index"]: gl for gl in t["m_GlyphTable"]}
    todo = [letter for letter in parse_chars(chars) if ord(letter.char) not in have]
    donor_chars = "".join(c for pairs in (donors.ACUTE_PAIRS_LOWER, donors.ACUTE_PAIRS_UPPER,
                                          donors.DOT_PAIRS_LOWER, donors.DOT_PAIRS_UPPER,
                                          donors.OGONEK_PAIRS, donors.STROKE_PAIRS) for c, _ in pairs)
    skip = {s.char for s in font_report(font, donor_chars) if not s.ok} | {letter.char for letter in todo}
    composer = Composer(profile, skip)
    tiles, sources = [], {}
    for letter in todo:
        base_gid = have.get(ord(letter.base))
        made = composer.mark(letter) if base_gid is not None else None
        if made is None:
            continue
        mark, method, source = made
        base = glyphs[base_gid]
        bm = base["m_Metrics"]
        b_left, b_top = _frame_left_top(bm, mode)
        b_w, b_h = base["m_GlyphRect"]["m_Width"], base["m_GlyphRect"]["m_Height"]
        mx0, my0, mx1, my1 = (v / scale for v in mark.bounds)
        left, right = min(b_left, int(np.floor(mx0))), max(b_left + b_w, int(np.ceil(mx1)))
        top, bottom = max(b_top, int(np.ceil(my1))), min(b_top - b_h, int(np.floor(my0)))
        w, h = right - left, top - bottom
        # znak: pole odległości w tej samej ramce, nadpróbkowane
        ss = int(np.clip(round(SUPERSAMPLE_BUDGET / max(w, h, 1)), 2, SUPERSAMPLE))
        grid = cov.Grid((left - pad) * scale, (bottom - pad) * scale, scale / ss, (w + 2 * pad) * ss,
                        (h + 2 * pad) * ss)
        cover = cov.coverage(cov.path_edges(mark), grid)[::-1]
        if mode in SDF_MODES:
            field_ = sdf(cover, spread * ss)
            ys = np.arange(h + 2 * pad) * ss + ss // 2
            xs = np.arange(w + 2 * pad) * ss + ss // 2
            mark_px = field_[np.ix_(ys, xs)]
        else:
            mark_px = cover.reshape(h + 2 * pad, ss, w + 2 * pad, ss).mean(axis=(1, 3))
        image = (mark_px * 255).round().astype(np.uint8)
        # baza: kafelek z atlasu w swoim miejscu nowej ramki; suma kształtów = maksimum pól
        base_tile = glyph_tile(t, atlas, base)
        oy, ox = top - b_top, b_left - left
        region = image[oy:oy + base_tile.shape[0], ox:ox + base_tile.shape[1]]
        np.maximum(region, base_tile[:region.shape[0], :region.shape[1]], out=region)
        bx1 = bm["m_HorizontalBearingX"] + bm["m_Width"]
        by0 = bm["m_HorizontalBearingY"] - bm["m_Height"]
        x0, x1 = min(bm["m_HorizontalBearingX"], mx0), max(bx1, mx1)
        y0, y1 = min(by0, my0), max(bm["m_HorizontalBearingY"], my1)
        metrics = {"m_Width": _q64(x1 - x0), "m_Height": _q64(y1 - y0),
                   "m_HorizontalBearingX": _q64(x0), "m_HorizontalBearingY": _q64(y1),
                   "m_HorizontalAdvance": float(bm["m_HorizontalAdvance"])}
        if mode in HINTED_MODES:  # metryki całkowite = ramka bitmapy, jak w TMP
            metrics.update({"m_Width": float(w), "m_Height": float(h),
                            "m_HorizontalBearingX": float(left), "m_HorizontalBearingY": float(top)})
        tiles.append(Tile(letter.char, image, w, h, metrics))
        sources[letter.char] = f"{method}: {source}"
    return tiles, sources
