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
from .polish import BY_CHAR, Mark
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


def is_old_format(t: dict) -> bool:
    """Czy font asset pochodzi ze starego TMP (< 1.4: ``m_glyphInfoList``)."""
    return "m_glyphInfoList" in t and "m_GlyphTable" not in t


def _render_mode(t: dict) -> int:
    if is_old_format(t):
        raw = int((t.get("fontCreationSettings") or {}).get("renderMode", 6))
        if raw in SDF_MODES or raw in HINTED_MODES or raw in (4117, 4118):
            return raw
        if raw == 0:
            return 4117
        if raw == 1:
            return 4121
        if raw == 2:
            return 4118
        if raw == 3:
            return 4122
        return 4134
    return int(t.get("m_AtlasRenderMode", 4165))


def _atlas_info(t: dict) -> tuple[int, int, int, float, float, float]:
    """``(atlas_w, atlas_h, pad, point_size, ascent, descent)`` dla obu formatów TMP."""
    if is_old_format(t):
        info = t.get("m_fontInfo") or {}
        w = int(info.get("AtlasWidth", 0))
        h = int(info.get("AtlasHeight", 0))
        pad = int(info.get("Padding", 5))
        pt = float(info.get("PointSize", 32))
        ascent = float(info.get("Ascender", h * 0.1))
        descent = float(info.get("Descender", -ascent * 0.3))
        return w, h, pad, pt, ascent, descent
    w = int(t["m_AtlasWidth"])
    h = int(t["m_AtlasHeight"])
    pad = int(t["m_AtlasPadding"])
    face = t.get("m_FaceInfo") or {}
    pt = float(face.get("m_PointSize", 32))
    ascent = float(face.get("m_AscentLine", h * 0.1))
    descent = float(face.get("m_DescentLine", -ascent * 0.3))
    return w, h, pad, pt, ascent, descent


def _pages(atlas: np.ndarray | list[np.ndarray] | tuple[np.ndarray, ...]) -> list[np.ndarray]:
    return list(atlas) if isinstance(atlas, (list, tuple)) else [atlas]


def _page(atlas: np.ndarray | list[np.ndarray] | tuple[np.ndarray, ...], glyph: dict) -> np.ndarray:
    pages = _pages(atlas)
    return pages[min(int(glyph.get("m_AtlasIndex", 0)), len(pages) - 1)]


def _normalized_glyphs(t: dict, atlas_h: int) -> dict[int, dict]:
    """Mapa ``glyph_index -> znormalizowany słownik`` niezależna od wersji TMP."""
    if not is_old_format(t):
        return {g["m_Index"]: g for g in t.get("m_GlyphTable") or []}
    out = {}
    for g in t.get("m_glyphInfoList") or []:
        gid = int(g["id"])
        gw, gh = int(round(g["width"])), int(round(g["height"]))
        gx, gy = int(round(g["x"])), atlas_h - int(round(g["y"] + g["height"]))
        out[gid] = {
            "m_Index": gid,
            "m_AtlasIndex": int(g.get("atlasIndex", 0)),
            "m_Metrics": {
                "m_Width": float(g["width"]),
                "m_Height": float(g["height"]),
                "m_HorizontalBearingX": float(g["xOffset"]),
                "m_HorizontalBearingY": float(g["yOffset"]),
                "m_HorizontalAdvance": float(g["xAdvance"]),
            },
            "m_GlyphRect": _rect(gx, gy, gw, gh),
        }
    return out


def _grow(t: dict, atlas: np.ndarray, free_rects: list[dict] | None = None) -> np.ndarray:
    """Podwaja wysokość atlasu; dotychczasowe glify zachowują pozycję w teksturze."""
    old_h, w = atlas.shape
    bigger = np.zeros((old_h * 2, w), dtype=atlas.dtype)
    bigger[old_h:] = atlas                      # dół tekstury (Y od 0) bez zmian
    added_free = _rect(0, old_h, w, old_h)
    if free_rects is not None:
        free_rects.append(added_free)
    if is_old_format(t):
        if isinstance(t.get("m_fontInfo"), dict):
            t["m_fontInfo"]["AtlasHeight"] = old_h * 2
        if isinstance(t.get("fontCreationSettings"), dict) and "atlasHeight" in t["fontCreationSettings"]:
            t["fontCreationSettings"]["atlasHeight"] = old_h * 2
        for g in t.get("m_glyphInfoList") or []:
            g["y"] = float(g["y"]) + old_h
    else:
        t["m_FreeGlyphRects"] = list(t.get("m_FreeGlyphRects") or []) + [added_free]
        t["m_AtlasHeight"] = old_h * 2
        if isinstance(t.get("m_CreationSettings"), dict) and "atlasHeight" in t["m_CreationSettings"]:
            t["m_CreationSettings"]["atlasHeight"] = old_h * 2
    return bigger


# --- wpisy ------------------------------------------------------------------------

def _inherit_kerning(t: dict, new_from_base: dict[int, int]) -> int:
    if is_old_format(t):
        info = t.get("m_kerningInfo") or {}
        pairs = info.get("kerningPairs")
        if not pairs or not new_from_base:
            return 0
        by_base: dict[int, list[int]] = {}
        for new, base in new_from_base.items():
            by_base.setdefault(base, []).append(new)
        seen = {(int(p["AscII_Left"]), int(p["AscII_Right"])) for p in pairs}
        added = 0
        for p in list(pairs):
            first, second = int(p["AscII_Left"]), int(p["AscII_Right"])
            for a in [first] + by_base.get(first, []):
                for b in [second] + by_base.get(second, []):
                    if (a, b) in seen:
                        continue
                    seen.add((a, b))
                    clone = copy.deepcopy(p)
                    clone["AscII_Left"], clone["AscII_Right"] = a, b
                    pairs.append(clone)
                    added += 1
        return added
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
    if is_old_format(t):
        return {int(g["id"]): int(g["id"]) for g in (t.get("m_glyphInfoList") or []) if g.get("id") is not None}
    return {c["m_Unicode"]: c["m_GlyphIndex"] for c in t.get("m_CharacterTable") or []}


def _initial_free_rects(t: dict, atlas_w: int, atlas_h: int, pad: int, atlas_index: int = 0) -> list[dict]:
    if not is_old_format(t):
        if atlas_index == 0 and t.get("m_FreeGlyphRects") is not None:
            return [r for r in t["m_FreeGlyphRects"] if r["m_Width"] > 0 and r["m_Height"] > 0]
        free = [_rect(0, 0, atlas_w, atlas_h)]
        for g in t.get("m_GlyphTable") or []:
            if int(g.get("m_AtlasIndex", 0)) != atlas_index:
                continue
            r = g["m_GlyphRect"]
            if r["m_Width"] <= 0 or r["m_Height"] <= 0:
                continue
            free = split_free(
                free,
                _rect(r["m_X"] - pad, r["m_Y"] - pad, r["m_Width"] + 2 * pad, r["m_Height"] + 2 * pad),
            )
        return free
    free = [_rect(0, 0, atlas_w, atlas_h)]
    for g in t.get("m_glyphInfoList") or []:
        gw, gh = int(round(g["width"])), int(round(g["height"]))
        if gw <= 0 or gh <= 0:
            continue
        used = _rect(int(round(g["x"])) - pad, atlas_h - int(round(g["y"] + g["height"])) - pad,
                     gw + 2 * pad, gh + 2 * pad)
        free = split_free(free, used)
    return free


def patch(t: dict, atlas: np.ndarray, tiles: list[Tile], replace: bool = False,
          gid_from_font: bool = False, allow_grow: bool = True,
          atlas_index: int = 0) -> tuple[np.ndarray, PatchReport]:
    """Wstawia kafelki do atlasu i tabel font assetu. Zwraca (nowy atlas, raport).

    ``t`` jest modyfikowany w miejscu (obsługiwany jest nowy i stary format TMP).
    """
    report = PatchReport()
    old_fmt = is_old_format(t)
    atlas_w, atlas_h, pad, _, _, _ = _atlas_info(t)
    atlas = atlas.copy()
    if atlas_index == 0 and atlas.shape != (atlas_h, atlas_w):
        raise ValueError(f"atlas {atlas.shape[::-1]} nie zgadza się z assetem {atlas_w}x{atlas_h}")
    free_rects = _initial_free_rects(t, atlas.shape[1], atlas.shape[0], pad, atlas_index=atlas_index)
    chars = characters(t)
    if old_fmt:
        glyphs = {}
    else:
        t.setdefault("m_UsedGlyphRects", [])
        glyphs = {g["m_Index"]: g for g in t["m_GlyphTable"]}
    next_gid = max(glyphs, default=0) + 1
    new_from_base: dict[int, int] = {}
    for tile in sorted(tiles, key=lambda tl: -(tl.rect_h + 2 * pad) * (tl.rect_w + 2 * pad)):
        code = ord(tile.char)
        if code in chars and not replace:
            report.skipped.append((tile.char, "asset już ma ten znak"))
            continue
        w, h = tile.rect_w + 2 * pad, tile.rect_h + 2 * pad
        box = _place(free_rects, w, h)
        while box is None or not _clear_area(atlas, box):
            if box is not None:  # wolny prostokąt, ale z tuszem - nie ufamy mu
                free_rects = split_free(free_rects, box)
                if not old_fmt and atlas_index == 0:
                    t["m_FreeGlyphRects"] = free_rects
            elif atlas_index > 0 or not allow_grow or atlas.shape[0] >= 8192:
                raise ValueError(f"brak miejsca w atlasie na „{tile.char}”")
            else:
                atlas = _grow(t, atlas, free_rects)
                report.grown_to = (atlas.shape[1], atlas.shape[0])
            box = _place(free_rects, w, h)
        _blit(atlas, box, tile.image)
        free_rects = split_free(free_rects, box)
        if old_fmt:
            glyph_y = float(atlas.shape[0] - (box["m_Y"] + pad + tile.rect_h))
            entry = {
                "id": code,
                "x": float(box["m_X"] + pad),
                "y": glyph_y,
                "width": float(tile.rect_w),
                "height": float(tile.rect_h),
                "xOffset": float(tile.metrics["m_HorizontalBearingX"]),
                "yOffset": float(tile.metrics["m_HorizontalBearingY"]),
                "xAdvance": float(tile.metrics["m_HorizontalAdvance"]),
                "scale": 1.0,
            }
            if code in chars and replace:
                t["m_glyphInfoList"] = [g for g in t["m_glyphInfoList"] if int(g["id"]) != code]
            t["m_glyphInfoList"].append(entry)
            chars[code] = code
            gid = code
        else:
            if atlas_index == 0:
                t["m_UsedGlyphRects"].append(box)
                t["m_FreeGlyphRects"] = free_rects
            if gid_from_font and tile.font_gid and tile.font_gid not in glyphs:
                gid = tile.font_gid
            else:
                gid = next_gid
            next_gid = max(next_gid, gid) + 1
            glyph = {"m_Index": gid, "m_Metrics": dict(tile.metrics),
                     "m_GlyphRect": _rect(box["m_X"] + pad, box["m_Y"] + pad, tile.rect_w, tile.rect_h),
                     "m_Scale": 1.0, "m_AtlasIndex": atlas_index}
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
    if old_fmt:
        t["m_glyphInfoList"].sort(key=lambda g: int(g["id"]))
    else:
        t["m_GlyphTable"].sort(key=lambda g: g["m_Index"])
        t["m_CharacterTable"].sort(key=lambda c: c["m_Unicode"])
    return atlas, report


# --- podgląd z samego atlasu ----------------------------------------------------------

def render_text(t: dict, atlas: np.ndarray | list[np.ndarray], text: str, scale: float = 1.0,
                render_mode: int | None = None) -> np.ndarray:
    """Napis złożony z kafelków atlasu - to, co pokaże TMP (bez efektów materiału).

    Wynik: obraz w skali szarości (0 = tło, 255 = tusz), wiersz 0 = góra.
    Znak spoza assetu rysuje się jako pusta ramka.
    """
    pages = _pages(atlas)
    mode = render_mode if render_mode is not None else _render_mode(t)
    _, _, pad, _, ascent, descent = _atlas_info(t)
    chars = characters(t)
    glyphs = _normalized_glyphs(t, pages[0].shape[0])
    k = scale
    width = int(sum(glyphs[chars[ord(c)]]["m_Metrics"]["m_HorizontalAdvance"] if ord(c) in chars
                    else ascent * 0.6 for c in text) * k) + 4 * pad + 8
    height = int((ascent - descent) * k) + 8
    out = np.zeros((height, width), dtype=np.float32)
    base = 4 + ascent * k
    pen = 4.0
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
            tile = glyph_tile(t, pages, g)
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


def glyph_tile(t: dict, atlas: np.ndarray | list[np.ndarray], glyph: dict) -> np.ndarray:
    """Kafelek glifu z atlasu razem z marginesem (wiersz 0 = góra)."""
    tex = _page(atlas, glyph)
    _, _, pad, _, _, _ = _atlas_info(t)
    if "m_GlyphRect" not in glyph:
        gw, gh = int(round(glyph["width"])), int(round(glyph["height"]))
        gx = int(round(glyph["x"]))
        top = int(round(glyph["y"])) - pad
        r = _rect(gx, tex.shape[0] - (int(round(glyph["y"])) + gh), gw, gh)
    else:
        r = glyph["m_GlyphRect"]
        top = tex.shape[0] - (r["m_Y"] + r["m_Height"] + pad)
    left = r["m_X"] - pad
    out = np.zeros((r["m_Height"] + 2 * pad, r["m_Width"] + 2 * pad), dtype=np.uint8)
    y0, y1 = max(top, 0), min(top + out.shape[0], tex.shape[0])
    x0, x1 = max(left, 0), min(left + out.shape[1], tex.shape[1])
    if y1 > y0 and x1 > x0:
        out[y0 - top:y1 - top, x0 - left:x1 - left] = tex[y0:y1, x0:x1]
    return out


def reconstruct_font(t: dict, atlas: np.ndarray | list[np.ndarray], scale: int = RECONSTRUCT) -> TTFont:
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

    pages = _pages(atlas)
    _, _, pad, point_size, raw_ascent, raw_descent = _atlas_info(t)
    mode = _render_mode(t)
    face = t.get("m_FaceInfo") or {}
    old_info = t.get("m_fontInfo") or {}
    glyphs = _normalized_glyphs(t, pages[0].shape[0])
    order, cmap, outlines, metrics = [".notdef"], {}, {".notdef": pathops.Path()}, {".notdef": (0, 0)}
    for code, gid in sorted(characters(t).items()):
        glyph = glyphs.get(gid)
        if glyph is None or code < 32:
            continue
        name = f"uni{code:04X}"
        m, r = glyph["m_Metrics"], glyph["m_GlyphRect"]
        path = pathops.Path()
        if r["m_Width"] and r["m_Height"]:
            tile = glyph_tile(t, pages, glyph)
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
    upm = int(min(max(round(point_size * scale), 16), 16384))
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
    ascent = round(raw_ascent * scale)
    descent = round(raw_descent * scale)
    fb.setupHorizontalHeader(ascent=ascent, descent=descent)
    fb.setupNameTable({
        "familyName": str(face.get("m_FamilyName") or old_info.get("Name") or t.get("m_Name", "Atlas")),
        "styleName": str(face.get("m_StyleName") or "Regular"),
    })
    fb.setupOS2(sTypoAscender=ascent, sTypoDescender=descent, usWinAscent=ascent, usWinDescent=-descent)
    fb.setupPost()
    return fb.font


def _direct_atlas_mark(
    t: dict, atlas: np.ndarray, glyphs: dict[int, dict], have: dict[int, int],
    profile, scale: int, mode: int, pad: int, letter, method: str, source: str,
    mark, left: int, top: int, w: int, h: int, mark_px: np.ndarray,
) -> np.ndarray | None:
    """Kopiuje znak diakrytyczny (kreskę/kropkę) wprost z kafelka dawcy w atlasie."""
    from PIL import Image

    from . import donors
    from . import geometry as g

    if letter.mark not in (Mark.ACUTE, Mark.DOT) or method != "font" or "lustro" in source or " z " not in source:
        return None
    tag = source.split(" z ", 1)[1].strip()
    if tag.startswith("U+"):
        try:
            src_char = chr(int(tag[2:], 16))
        except ValueError:
            return None
    elif len(tag) == 1:
        src_char = tag
    else:
        return None
    donor_gid = have.get(ord(src_char))
    donor_glyph = glyphs.get(donor_gid) if donor_gid is not None else None
    if donor_glyph is None or not donor_glyph["m_GlyphRect"]["m_Width"] or not donor_glyph["m_GlyphRect"]["m_Height"]:
        return None
    if not profile.has(src_char):
        return None

    pair_bases = dict(donors.ACUTE_PAIRS_LOWER + donors.ACUTE_PAIRS_UPPER
                      + donors.DOT_PAIRS_LOWER + donors.DOT_PAIRS_UPPER)
    m_box = g.bounds(mark)
    if m_box is None:
        return None
    donor_mark_box = None
    src_base_y1: float | None = None
    if src_char in pair_bases and profile.has(pair_bases[src_char]):
        base_ch = pair_bases[src_char]
        base_box = profile.box(base_ch)
        if base_box is not None:
            src_base_y1 = base_box.y1
            diff = donors._above(g.difference(profile.path(src_char), profile.path(base_ch)), base_box)
            donor_mark_box = g.bounds(diff)
    elif src_char in ("i", "j"):
        parts = g.contours(profile.path(src_char))
        matching = []
        for idx, part in enumerate(parts):
            pb = g.bounds(part)
            if pb and abs(pb.width - m_box.width) <= 2.0 and abs(pb.height - m_box.height) <= 2.0:
                matching.append((pb.y1, idx, pb))
        if matching:
            matching.sort(reverse=True)
            _, best_idx, donor_mark_box = matching[0]
            other_tops = [g.bounds(p).y1 for i, p in enumerate(parts) if i != best_idx and g.bounds(p)]
            src_base_y1 = max(other_tops) if other_tops else None
    else:
        donor_mark_box = profile.box(src_char)

    if donor_mark_box is None:
        return None

    mx0_px, my0_px, mx1_px, my1_px = (v / scale for v in mark.bounds)
    shift_x = mx0_px - donor_mark_box.x0 / scale
    shift_y = my1_px - donor_mark_box.y1 / scale
    d_left, d_top = _frame_left_top(donor_glyph["m_Metrics"], mode)
    donor_tile = glyph_tile(t, atlas, donor_glyph)
    dst_w, dst_h = w + 2 * pad, h + 2 * pad
    c_x = (left - d_left) - shift_x
    c_y = (d_top - top) + shift_y
    sampled = np.asarray(
        Image.fromarray(donor_tile).transform(
            (dst_w, dst_h), Image.AFFINE, (1.0, 0.0, c_x, 0.0, 1.0, c_y),
            resample=Image.BICUBIC, fillcolor=0,
        ),
        dtype=np.float32,
    )
    col0 = max(0, int(np.floor(mx0_px - (left - pad) - pad - 1)))
    col1 = min(dst_w, int(np.ceil(mx1_px - (left - pad) + pad + 1)))
    row0 = max(0, int(np.floor((top + pad) - my1_px - pad - 1)))
    row1 = min(dst_h, int(np.ceil((top + pad) - my0_px + pad + 1)))
    mask = np.zeros_like(sampled)
    if col1 > col0 and row1 > row0:
        mask[row0:row1, col0:col1] = sampled[row0:row1, col0:col1]
    sampled = mask

    if src_base_y1 is not None:
        src_base_top_px = src_base_y1 / scale
        donor_mark_bot_px = donor_mark_box.y0 / scale
        gap_px = donor_mark_bot_px - src_base_top_px
        if gap_px < 1.5:
            return None
        row_y = (top + pad) - (np.arange(dst_h, dtype=np.float32)[:, None] + 0.5)
        dy_src = row_y - shift_y
        weight = np.clip((dy_src - src_base_top_px) / gap_px, 0.0, 1.0)
        blended = weight * sampled + (1.0 - weight) * (mark_px * 255.0)
        return np.clip(blended, 0, 255).round().astype(np.uint8)
    return np.clip(sampled, 0, 255).round().astype(np.uint8)


def tiles_from_atlas(t: dict, atlas: np.ndarray | list[np.ndarray], chars: str, spread: float | None = None,
                     scale: int | None = None, drawn_accents: bool = False,
                     mirror_grave: bool = True, replace: bool = False) -> tuple[list[Tile], dict[str, str]]:
    """Kafelki brakujących liter złożone w atlasie: baza z atlasu + znak z FontPL.

    Litera bazowa zostaje piksel w piksel taka, jak w atlasie gry; dorysowany jest
    tylko znak (kreska, kropka, ogonek, kreska ł), dobrany przez FontPL do kroju
    odtworzonego z atlasu (kreski i kropki najchętniej kopiowane wprost z dawców
    w atlasie: ó, é, kropka nad i). Zwraca (kafelki, {znak: skąd znak}).
    """
    from . import donors
    from .compose import Composer
    from .inspect import report as font_report
    from .polish import parse_chars
    from .profile import FontProfile

    pages = _pages(atlas)
    _, _, pad, point_size, _, _ = _atlas_info(t)
    mode = _render_mode(t)
    spread = float(spread if spread is not None else pad + 1)
    if scale is None:
        ps = max(point_size, 1.0)
        target = 160 if mode in SDF_MODES else 128
        scale = min(max(int(np.ceil(target / ps)), 2 if ps >= 64 else RECONSTRUCT), 16)
    font = reconstruct_font(t, pages, scale)
    profile = FontProfile(font)
    have = characters(t)
    glyphs = _normalized_glyphs(t, pages[0].shape[0])
    todo = [letter for letter in parse_chars(chars) if replace or ord(letter.char) not in have]
    donor_chars = "".join(c for pairs in (donors.ACUTE_PAIRS_LOWER, donors.ACUTE_PAIRS_UPPER,
                                          donors.DOT_PAIRS_LOWER, donors.DOT_PAIRS_UPPER,
                                          donors.OGONEK_PAIRS, donors.STROKE_PAIRS) for c, _ in pairs)
    skip = {s.char for s in font_report(font, donor_chars) if not s.ok} | {letter.char for letter in todo}
    composer = Composer(profile, skip, drawn_accents=drawn_accents, mirror_grave=mirror_grave)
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
        direct = _direct_atlas_mark(t, atlas, glyphs, have, profile, scale, mode, pad,
                                    letter, method, source, mark, left, top, w, h, mark_px)
        image = direct if direct is not None else (mark_px * 255).round().astype(np.uint8)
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
