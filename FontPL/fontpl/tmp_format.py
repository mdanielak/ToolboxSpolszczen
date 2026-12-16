"""Format font assetu TextMeshPro: jedno miejsce wiedzy o obu wersjach TMP.

Nowy format (TMP 1.4+/3.x/Unity 6): ``m_GlyphTable``, ``m_CharacterTable``, ``m_FaceInfo``.
Stary format (TMP < 1.4): ``m_glyphInfoList``, ``m_fontInfo``, ``fontCreationSettings``.

Moduł działa na słownikach typetree i nie wymaga numpy ani UnityPy, więc mogą go
używać zarówno skanowanie gry (``unity_game``), jak i edycja atlasów (``tmp_atlas``).
Odczyt to funkcje poniżej; zapis (nowy glif, powiększenie atlasu, kerning) idzie
przez ``adapter(t)`` - ``tmp_atlas`` pakuje kafelki i nie pyta, który to format.
"""

from __future__ import annotations

import copy
from collections.abc import Iterable

# GlyphRenderMode z TextCore. Pole odległości: SDF, SDF8, SDF16, SDF32, SDFAA, SDFAA_HINTED.
# Bez pola: RASTER 4118, RASTER_HINTED 4122, SMOOTH 4117, SMOOTH_HINTED 4121.
SDF_MODES = {4134, 8230, 16422, 32806, 4165, 4169}
HINTED_MODES = {4121, 4122, 4169}   # SMOOTH_HINTED, RASTER_HINTED, SDFAA_HINTED
# klasyczne SDF (SDF, SDF8, SDF16, SDF32): ramka glifu z zaokrąglonych krawędzi, nie floor/ceil
ROUNDED_MODES = {4134, 8230, 16422, 32806}

# Atlas sprite'ów TMP też ma m_GlyphTable i m_CharacterTable - font ma dodatkowo m_FaceInfo.
NEW_FORMAT_FIELDS = frozenset({"m_GlyphTable", "m_CharacterTable", "m_FaceInfo"})
OLD_FORMAT_FIELD = "m_glyphInfoList"


def is_font_asset(fields: dict | Iterable[str] | None) -> bool:
    """Czy typetree (słownik) albo zbiór nazw pól opisuje font asset TMP w dowolnym formacie."""
    if fields is None or isinstance(fields, (str, bytes)):
        return False
    names = set(fields.keys() if isinstance(fields, dict) else fields)
    return NEW_FORMAT_FIELDS <= names or OLD_FORMAT_FIELD in names


def is_old_format(t: dict) -> bool:
    """Czy font asset pochodzi ze starego TMP (< 1.4: ``m_glyphInfoList``)."""
    return OLD_FORMAT_FIELD in t and "m_GlyphTable" not in t


def atlas_render_mode(t: dict) -> int:
    """Tryb renderowania atlasu w numeracji nowego TMP (``GlyphRenderMode``) dla obu formatów."""
    if is_old_format(t):
        raw = int((t.get("fontCreationSettings") or {}).get("renderMode", 6))
        if raw in SDF_MODES or raw in HINTED_MODES or raw in (4117, 4118):
            return raw
        return {0: 4117, 1: 4121, 2: 4118, 3: 4122}.get(raw, 4134)
    return int(t.get("m_AtlasRenderMode", 4165))


def atlas_info(t: dict) -> tuple[int, int, int, float, float, float]:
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
    w = int(t.get("m_AtlasWidth") or 0)
    h = int(t.get("m_AtlasHeight") or 0)
    pad = int(t.get("m_AtlasPadding") or 0)
    face = t.get("m_FaceInfo") or {}
    pt = float(face.get("m_PointSize", 32))
    ascent = float(face.get("m_AscentLine", h * 0.1))
    descent = float(face.get("m_DescentLine", -ascent * 0.3))
    return w, h, pad, pt, ascent, descent


def characters(t: dict) -> dict[int, int]:
    """Kod znaku -> indeks glifu."""
    if is_old_format(t):
        return {int(g["id"]): int(g["id"]) for g in (t.get("m_glyphInfoList") or []) if g.get("id") is not None}
    return {c["m_Unicode"]: c["m_GlyphIndex"] for c in t.get("m_CharacterTable") or []}


def is_dynamic(t: dict) -> bool:
    """Atlas dopisywany w czasie gry (tylko nowy format)."""
    return not is_old_format(t) and t.get("m_AtlasPopulationMode") == 1


def fallback_pptrs(t: dict) -> list[dict]:
    """Odwołania do fontów zapasowych w polu właściwym dla formatu."""
    return list(t.get("fallbackFontAssets" if is_old_format(t) else "m_FallbackFontAssetTable") or [])


def rect(x, y, w, h) -> dict:
    """Prostokąt w atlasie w układzie nowego TMP (Y od dołu tekstury)."""
    return {"m_X": int(x), "m_Y": int(y), "m_Width": int(w), "m_Height": int(h)}


def glyphs(t: dict, atlas_h: int) -> dict[int, dict]:
    """Mapa ``glyph_index -> glif`` w kształcie nowego TMP (``m_GlyphRect``, ``m_Metrics``) dla obu formatów."""
    return adapter(t).glyphs(t, atlas_h)


def inherit_kerning(t: dict, new_from_base: dict[int, int]) -> int:
    """Kopiuje pary kerningu litery bazowej na nowe glify (``ą`` dostaje pary ``a``). Zwraca liczbę par."""
    fmt = adapter(t)
    pairs = fmt.kerning_pairs(t)
    if not pairs or not new_from_base:
        return 0
    by_base: dict[int, list[int]] = {}
    for new, base in new_from_base.items():
        by_base.setdefault(base, []).append(new)
    seen = {fmt.pair(p) for p in pairs}
    added = 0
    for p in list(pairs):
        first, second = fmt.pair(p)
        for a in [first] + by_base.get(first, []):
            for b in [second] + by_base.get(second, []):
                if (a, b) in seen:
                    continue
                seen.add((a, b))
                pairs.append(fmt.retarget(copy.deepcopy(p), a, b))
                added += 1
    return added


class _NewFormat:
    """TMP 1.4+/3.x/Unity 6: ``m_GlyphTable`` + ``m_CharacterTable``, wolne miejsce w ``m_FreeGlyphRects``."""

    def glyphs(self, t, atlas_h):
        return {g["m_Index"]: g for g in t.get("m_GlyphTable") or []}

    def stored_free_rects(self, t, atlas_index):
        if atlas_index == 0 and t.get("m_FreeGlyphRects") is not None:
            return [r for r in t["m_FreeGlyphRects"] if r["m_Width"] > 0 and r["m_Height"] > 0]
        return None

    def store_free_rects(self, t, free, atlas_index):
        if atlas_index == 0:
            t["m_FreeGlyphRects"] = free

    def grow(self, t, old_h, added_free):
        t["m_FreeGlyphRects"] = list(t.get("m_FreeGlyphRects") or []) + [added_free]
        t["m_AtlasHeight"] = old_h * 2
        if isinstance(t.get("m_CreationSettings"), dict) and "atlasHeight" in t["m_CreationSettings"]:
            t["m_CreationSettings"]["atlasHeight"] = old_h * 2

    def add_glyph(self, t, code, box, pad, size, metrics, atlas_h, atlas_index, replace, want_gid=0):
        """Wpisuje glif i znak; ``box`` to zajęte miejsce z marginesem ``pad``. Zwraca indeks glifu."""
        table = t["m_GlyphTable"]
        if atlas_index == 0:
            t.setdefault("m_UsedGlyphRects", []).append(box)
        used = {g["m_Index"] for g in table}
        gid = want_gid if want_gid and want_gid not in used else max(used, default=0) + 1
        if replace:
            mapping = characters(t)
            old_gid = mapping[code]
            if old_gid in used and list(mapping.values()).count(old_gid) == 1:
                gid = old_gid
                table[:] = [g for g in table if g["m_Index"] != gid]
        glyph = {"m_Index": gid, "m_Metrics": dict(metrics),
                 "m_GlyphRect": rect(box["m_X"] + pad, box["m_Y"] + pad, *size),
                 "m_Scale": 1.0, "m_AtlasIndex": atlas_index}
        if table and "m_ClassDefinitionType" in table[0]:
            glyph["m_ClassDefinitionType"] = 0
        if replace:
            t["m_CharacterTable"] = [c for c in t["m_CharacterTable"] if c["m_Unicode"] != code]
        table.append(glyph)
        t["m_CharacterTable"].append({"m_ElementType": 1, "m_Unicode": code, "m_GlyphIndex": gid, "m_Scale": 1.0})
        return gid

    def finish(self, t):
        t["m_GlyphTable"].sort(key=lambda g: g["m_Index"])
        t["m_CharacterTable"].sort(key=lambda c: c["m_Unicode"])

    def kerning_pairs(self, t):
        return (t.get("m_FontFeatureTable") or {}).get("m_GlyphPairAdjustmentRecords")

    def pair(self, r):
        return r["m_FirstAdjustmentRecord"]["m_GlyphIndex"], r["m_SecondAdjustmentRecord"]["m_GlyphIndex"]

    def retarget(self, r, a, b):
        r["m_FirstAdjustmentRecord"]["m_GlyphIndex"], r["m_SecondAdjustmentRecord"]["m_GlyphIndex"] = a, b
        return r


class _OldFormat:
    """TMP < 1.4: ``m_glyphInfoList`` (indeks glifu = kod znaku, Y od góry tekstury), kerning po kodach."""

    def glyphs(self, t, atlas_h):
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
                "m_GlyphRect": rect(gx, gy, gw, gh),
            }
        return out

    def stored_free_rects(self, t, atlas_index):
        return None  # stary TMP nie zapisuje wolnego miejsca

    def store_free_rects(self, t, free, atlas_index):
        pass

    def grow(self, t, old_h, added_free):
        if isinstance(t.get("m_fontInfo"), dict):
            t["m_fontInfo"]["AtlasHeight"] = old_h * 2
        if isinstance(t.get("fontCreationSettings"), dict) and "atlasHeight" in t["fontCreationSettings"]:
            t["fontCreationSettings"]["atlasHeight"] = old_h * 2
        for g in t.get("m_glyphInfoList") or []:
            g["y"] = float(g["y"]) + old_h   # Y od góry: stare glify przesuwają się o dodaną wysokość

    def add_glyph(self, t, code, box, pad, size, metrics, atlas_h, atlas_index, replace, want_gid=0):
        w, h = size
        entry = {
            "id": code,
            "x": float(box["m_X"] + pad),
            "y": float(atlas_h - (box["m_Y"] + pad + h)),
            "width": float(w),
            "height": float(h),
            "xOffset": float(metrics["m_HorizontalBearingX"]),
            "yOffset": float(metrics["m_HorizontalBearingY"]),
            "xAdvance": float(metrics["m_HorizontalAdvance"]),
            "scale": 1.0,
        }
        if replace:
            t["m_glyphInfoList"] = [g for g in t["m_glyphInfoList"] if int(g["id"]) != code]
        t["m_glyphInfoList"].append(entry)
        return code

    def finish(self, t):
        t["m_glyphInfoList"].sort(key=lambda g: int(g["id"]))

    def kerning_pairs(self, t):
        return (t.get("m_kerningInfo") or {}).get("kerningPairs")

    def pair(self, p):
        return int(p["AscII_Left"]), int(p["AscII_Right"])

    def retarget(self, p, a, b):
        p["AscII_Left"], p["AscII_Right"] = a, b
        return p


_OLD, _NEW = _OldFormat(), _NewFormat()


def adapter(t: dict) -> _OldFormat | _NewFormat:
    """Zapis do font assetu w formacie tego assetu (stary albo nowy TMP)."""
    return _OLD if is_old_format(t) else _NEW
