"""Format font assetu TextMeshPro: jedno miejsce wiedzy o obu wersjach TMP.

Nowy format (TMP 1.4+/3.x/Unity 6): ``m_GlyphTable``, ``m_CharacterTable``, ``m_FaceInfo``.
Stary format (TMP < 1.4): ``m_glyphInfoList``, ``m_fontInfo``, ``fontCreationSettings``.

Moduł działa na słownikach typetree i nie wymaga numpy ani UnityPy, więc mogą go
używać zarówno skanowanie gry (``unity_game``), jak i edycja atlasów (``tmp_atlas``).
"""

from __future__ import annotations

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
