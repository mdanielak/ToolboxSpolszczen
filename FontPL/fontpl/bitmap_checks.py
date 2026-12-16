"""Kontrola zapisanych atlasów TMP i ostrzeżenia wizualne dla bitmap."""

import hashlib

import numpy as np

from . import pixel_art, tmp_format


def digest(pixels):
    return hashlib.sha256(np.ascontiguousarray(pixels)).digest()


def validate(tree, pages, chars):
    width, height, *_ = tmp_format.atlas_info(tree)
    if pages[0].shape[:2] != (height, width):
        return f"atlas {pages[0].shape[:2][::-1]} ≠ asset {width}x{height}"
    mapping = tmp_format.characters(tree)
    glyphs = tmp_format.glyphs(tree, height)
    errors = []
    for char in chars:
        glyph = glyphs.get(mapping.get(ord(char)))
        if not glyph:
            errors.append(f"{char}: brak glifu")
            continue
        page = glyph.get("m_AtlasIndex", 0)
        if not 0 <= page < len(pages):
            errors.append(f"{char}: błędna strona {page}")
            continue
        rect = glyph["m_GlyphRect"]
        x, y, w, h = (rect["m_" + key] for key in ("X", "Y", "Width", "Height"))
        rows, cols = pages[page].shape[:2]
        if min(x, y) < 0 or min(w, h) <= 0 or x + w > cols or y + h > rows:
            errors.append(f"{char}: prostokąt poza atlasem lub pusty")
            continue
        metrics = glyph["m_Metrics"]
        values = [
            metrics["m_" + key]
            for key in ("Width", "Height", "HorizontalAdvance", "HorizontalBearingX", "HorizontalBearingY")
        ]
        if not np.isfinite(values).all() or min(values[:3]) <= 0:
            errors.append(f"{char}: błędne metryki")
        if not pixel_art.glyph_image(pages, glyph).any():
            errors.append(f"{char}: pusta bitmapa")
    return ", ".join(errors)


def warnings_for(tree, pages):
    """Próg jasności i obrys są heurystykami, więc zgłaszamy wyłącznie ostrzeżenia."""
    glyphs = tmp_format.glyphs(tree, len(pages[0]))
    table = tmp_format.characters(tree)
    warnings = []
    masks = {}
    for char in pixel_art.POLISH + "aenosi":
        glyph = glyphs.get(table.get(ord(char)))
        if not glyph or glyph.get("m_AtlasIndex", 0) not in range(len(pages)):
            continue
        tile = pixel_art.glyph_image(pages, glyph)
        if not tile[..., 3].any():
            continue
        _, light, core = pixel_art.ink(tile)
        metrics = glyph["m_Metrics"]
        y, x = np.nonzero(core)
        advance = round(metrics["m_HorizontalAdvance"])
        masks[char] = (
            advance,
            set(zip(x + round(metrics["m_HorizontalBearingX"]), y - round(metrics["m_HorizontalBearingY"]))),
        )
        if char in "ćńóśźĆŃÓŚŹ":
            ink = (tile[..., 3] > 0) & (light >= light[core].max() * 0.4)
            rows = np.flatnonzero(ink.any(axis=1))
            gaps = np.flatnonzero(np.diff(rows) > 1)
            if gaps.size:
                end = rows[gaps[0]] + 1
                tip = light[:end][ink[:end]]
                body = light[end:][core[end:]]
                if not body.size:
                    continue
                ratio = tip.mean() / max(1, body.mean())
                if ratio > 1.18 or ratio < 0.65:
                    warnings.append(f"{char}: jasność kreski względem litery {ratio:.0%}")
    for family in ("ćńóśź", "ĆŃÓŚŹ"):
        shapes = set()
        for char in family:
            if char in masks:
                tile = pixel_art.glyph_image(pages, glyphs[table[ord(char)]])
                mark = pixel_art.accent(tile)
                if mark is not None:
                    shapes.add((mark.shape, mark.tobytes()))
        if len(shapes) > 1:
            warnings.append(f"{family}: różne kształty kresek")
    collisions = []
    for first, (advance, points) in masks.items():
        right = {(x - advance, y) for x, y in points}
        for second, (_, following) in masks.items():
            if right & following:
                collisions.append(first + second)
    if collisions:
        warnings.append("Możliwe kolizje przed kerningiem: " + ", ".join(collisions[:12]))
    return warnings
