"""Obraz fontu: podgląd do akceptacji i glify do atlasów (bitmapa / SDF).

Render idzie przez FreeType (Pillow), czyli ten sam rasteryzer, z którego
korzysta większość silników przy generowaniu atlasów - podgląd pokazuje
kontury tak, jak zobaczy je gra, a nie jak narysowała je nasza geometria.
"""

from __future__ import annotations

import json
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .polish import ALL, BY_CHAR, SAMPLE

INK = (20, 20, 20)
PAPER = (255, 255, 255)
GUIDE = (190, 205, 235)
LABEL_FONT_SIZE = 15


def _font(path: Path, size: int, index: int = 0) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size, index=index)


def _label_font() -> ImageFont.ImageFont:
    try:
        return ImageFont.load_default(LABEL_FONT_SIZE)
    except TypeError:  # Pillow < 10.1
        return ImageFont.load_default()


# --- podgląd -------------------------------------------------------------------

LETTER_SIZE = 84
PAIR_SIZE = 96
SENTENCE_SIZES = (48, 28, 16, 12)
MISSING = (235, 225, 225)
ACCENT = (215, 45, 45)


@contextmanager
def _open_face(path: Path, index: int):
    from fontTools.ttLib import TTCollection, TTFont

    if path.suffix.lower() in (".ttc", ".otc"):
        coll = TTCollection(str(path))
        try:
            yield coll.fonts[index]
        finally:
            for font in coll.fonts:
                font.close()
    else:
        font = TTFont(str(path))
        try:
            yield font
        finally:
            font.close()


def _metrics(path: Path, index: int) -> tuple[float, float, float]:
    """(wysokość x, wysokość wersalików, upm) do linii pomocniczych."""
    from .profile import FontProfile

    with _open_face(path, index) as font:
        profile = FontProfile(font)
        return profile.x_height, profile.cap_height, profile.upm


def _present(path: Path, index: int, chars: str) -> set[str]:
    from .inspect import report

    with _open_face(path, index) as font:
        polish = "".join(c for c in dict.fromkeys(chars) if c in BY_CHAR)
        have = {s.char for s in report(font, polish) if s.ok} if polish else set()
        # pozostałe znaki (np. ASCII do atlasu): wystarczy, że są w cmap i nie są .notdef
        cmap, order = font.getBestCmap() or {}, font.getGlyphOrder()
        for c in chars:
            if c not in BY_CHAR and cmap.get(ord(c)) not in (None, order[0], ".notdef"):
                have.add(c)
        return have


def _letters_row(draw, path: Path, index: int, x: int, base: int, width: int) -> None:
    """18 liter z liniami: bazowa, wysokość x, wersaliki; brakujące jako szare pole."""
    f = _font(path, LETTER_SIZE, index)
    x_height, cap_height, upm = _metrics(path, index)
    for level in (0, x_height, cap_height):
        y = base - level * LETTER_SIZE / upm
        draw.line((0, y, width, y), fill=GUIDE)
    have = _present(path, index, ALL)
    for char in ALL:
        if char in have:
            draw.text((x, base), char, font=f, fill=INK, anchor="ls")
            x += f.getlength(char) + 6
        else:
            w = LETTER_SIZE * 0.5
            draw.rectangle((x, base - cap_height * LETTER_SIZE / upm, x + w, base), fill=MISSING)
            x += w + 6


def _needed_width(path: Path, index: int, text: str) -> float:
    """Szerokość najszerszego wiersza: litery albo zdanie w największym rozmiarze."""
    letters = _font(path, LETTER_SIZE, index)
    row = sum(max(letters.getlength(c), LETTER_SIZE * 0.5) + 6 for c in ALL)
    return max(row, _font(path, max(SENTENCE_SIZES), index).getlength(text))


def _detail_row_width(font: ImageFont.FreeTypeFont, chars: str) -> float:
    """Szerokość wiersza powiększenia 96px dla zadanych polskich znaków."""
    return sum(
        max(font.getlength(c), font.getlength(BY_CHAR[c].base), PAIR_SIZE * 0.5) + 14
        for c in chars
    ) + PAIR_SIZE * 0.3


def _render_pair_char(font: ImageFont.FreeTypeFont, char: str) -> tuple[np.ndarray, np.ndarray, int, int]:
    """Zwraca (maska_pl, maska_bazowa, pen_x, local_base) wyrównane na linii bazowej."""
    base_char = BY_CHAR[char].base
    b_pl = font.getbbox(char, anchor="ls") or (0, 0, 0, 0)
    b_base = font.getbbox(base_char, anchor="ls") or (0, 0, 0, 0)
    pen_x = max(20, -min(0, b_pl[0], b_base[0]) + 4)
    local_base = max(int(PAIR_SIZE * 1.3), -min(0, b_pl[1], b_base[1]) + 4)
    w = pen_x + max(int(font.getlength(char)), int(font.getlength(base_char)),
                    PAIR_SIZE, b_pl[2], b_base[2]) + 20
    h = max(int(PAIR_SIZE * 1.8), local_base + max(0, b_pl[3], b_base[3]) + 4)

    pl_img = Image.new("L", (w, h), 0)
    ImageDraw.Draw(pl_img).text((pen_x, local_base), char, font=font, fill=255, anchor="ls")
    base_img = Image.new("L", (w, h), 0)
    ImageDraw.Draw(base_img).text((pen_x, local_base), base_char, font=font, fill=255, anchor="ls")
    return np.asarray(pl_img, dtype=np.int16), np.asarray(base_img, dtype=np.int16), pen_x, local_base


def _detail_row(img: Image.Image, draw: ImageDraw.ImageDraw, font: ImageFont.FreeTypeFont,
                have: set[str], metrics: tuple[float, float, float], chars: str,
                x: float, base: int) -> None:
    """Powiększony rząd 96px: korpus bazowy w tuszu, dodane znaki diakrytyczne na czerwono."""
    x_height, cap_height, upm = metrics
    for level in (0, x_height, cap_height):
        gy = base - level * PAIR_SIZE / upm
        draw.line((0, gy, img.width, gy), fill=GUIDE)
    for char in chars:
        if char not in have:
            w = PAIR_SIZE * 0.5
            draw.rectangle((x, base - cap_height * PAIR_SIZE / upm, x + w, base), fill=MISSING)
            x += w + 14
            continue
        pl, base_arr, pen_x, local_base = _render_pair_char(font, char)
        ink = pl > 40
        diacritic = ink & (pl > base_arr + 40)
        fg = np.empty((*pl.shape, 3), dtype=np.uint8)
        fg[:] = INK
        fg[diacritic] = ACCENT
        mask = np.where(ink, pl, 0).astype(np.uint8)
        img.paste(Image.fromarray(fg, "RGB"), (int(round(x)) - pen_x, base - local_base),
                  Image.fromarray(mask, "L"))
        x += max(font.getlength(char), font.getlength(BY_CHAR[char].base)) + 14


def preview(font: Path, out: Path, before: Path | None = None, index: int = 0,
            text: str = SAMPLE) -> Path:
    """Arkusz do akceptacji: 18 liter z liniami pomocniczymi, zdanie próbne
    w rozmiarach typowych dla gier oraz powiększenie 96px z wyróżnieniem diakrytyków;
    z ``before`` - każdy wiersz "przed" i "po"."""
    variants = [("przed", before), ("po", font)] if before is not None else [("", font)]
    label = _label_font()
    left = 90
    pair_font = _font(font, PAIR_SIZE, index)
    detail_groups = (("detal 96px", ALL[:9]), ("96px cd.", ALL[9:]))
    detail_w = max(_detail_row_width(pair_font, chars) for _, chars in detail_groups)
    width = max(
        800,
        left + 40 + int(max(detail_w, *(_needed_width(path, index, text) for _, path in variants))),
    )
    row_h = int(LETTER_SIZE * 1.6)
    detail_h = int(PAIR_SIZE * 1.8)
    height = (
        40
        + len(variants) * row_h
        + sum(max(s + 26, 40) for s in SENTENCE_SIZES) * len(variants)
        + len(detail_groups) * detail_h
        + 30
    )
    img = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(img)
    draw.text((16, 10), font.name, font=label, fill=(110, 110, 110))
    y = 40
    for caption, path in variants:
        base = y + int(LETTER_SIZE * 1.15)
        _letters_row(draw, path, index, left, base, width)
        draw.text((16, base), caption, font=label, fill=(150, 150, 150), anchor="ls")
        y += row_h
    for caption, path in variants:
        for size in SENTENCE_SIZES:
            f = _font(path, size, index)
            base = y + size
            draw.text((left, base), text, font=f, fill=INK, anchor="ls")
            draw.text((16, base), f"{caption} {size}px".strip(), font=label,
                      fill=(150, 150, 150), anchor="ls")
            y += max(size + 26, 40)
    have = _present(font, index, ALL)
    metrics = _metrics(font, index)
    for caption, chars in detail_groups:
        base = y + int(PAIR_SIZE * 1.3)
        _detail_row(img, draw, pair_font, have, metrics, chars, left, base)
        if caption:
            draw.text((16, base), caption, font=label, fill=(150, 150, 150), anchor="ls")
        y += detail_h
    img = img.crop((0, 0, width, min(height, y + 20)))
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return out


# --- glify do atlasów ---------------------------------------------------------

@dataclass
class GlyphImage:
    char: str
    file: str
    width: int
    height: int
    bearing_x: int   # od punktu pióra do lewej krawędzi obrazka (px)
    bearing_y: int   # od linii bazowej do górnej krawędzi obrazka (px, w górę +)
    advance: float   # px
    padding: int     # px marginesu wliczonego w obrazek


def _mask(font: ImageFont.FreeTypeFont, char: str) -> tuple[np.ndarray, int, int]:
    """Maska znaku i położenie jej lewego-górnego rogu względem pióra na linii bazowej."""
    left, top, right, bottom = font.getbbox(char, anchor="ls")
    if right <= left or bottom <= top:  # glif bez tuszu (np. pusty kontur)
        return np.zeros((1, 1), dtype=np.float32), 0, 0
    w, h = right - left, bottom - top
    img = Image.new("L", (w, h), 0)
    ImageDraw.Draw(img).text((-left, -top), char, font=font, fill=255, anchor="ls")
    return np.asarray(img, dtype=np.float32) / 255.0, left, top


def _edt_sq(inside: np.ndarray, limit: float | None = None) -> np.ndarray:
    """Kwadrat odległości euklidesowej do najbliższego piksela ``inside``.

    Separowalna transformata (najpierw wiersze, potem kolumny), liczona
    przesunięciami całej tablicy - wektorowo w numpy, pamięć O(N²).
    Z ``limit`` szukamy tylko w oknie ±``limit`` px: odległości do ``limit``
    są dokładne, dalsze wychodzą >= prawdziwych (a SDF i tak je obcina),
    więc koszt to O(N² · limit) zamiast O(N³).
    """
    big = 1e12
    f = np.where(inside, 0.0, big)
    for axis in (1, 0):
        g = np.moveaxis(f, axis, -1)
        n = g.shape[-1]
        reach = n - 1 if limit is None else min(n - 1, int(np.ceil(limit)) + 1)
        out = g.copy()
        for k in range(1, reach + 1):
            kk = float(k * k)
            np.minimum(out[..., :-k], g[..., k:] + kk, out=out[..., :-k])
            np.minimum(out[..., k:], g[..., :-k] + kk, out=out[..., k:])
        f = np.moveaxis(out, -1, axis)
    return f


def sdf(coverage: np.ndarray, spread: float) -> np.ndarray:
    """Pole odległości ze znakiem w konwencji TextMeshPro: 0.5 na krawędzi,
    1 w środku, 0 na zewnątrz, gradient na ``spread`` pikseli."""
    inside = coverage >= 0.5
    limit = spread + 2  # dalej wartość i tak jest obcięta do 0 albo 1
    d_out = np.sqrt(_edt_sq(inside, limit))
    d_in = np.sqrt(_edt_sq(~inside, limit))
    signed = np.where(inside, d_in - 0.5, -(d_out - 0.5))
    return np.clip(0.5 + signed / (2 * spread), 0.0, 1.0)


def export_glyphs(font_path: Path, out_dir: Path, size: int, chars: str = ALL,
                  sdf_spread: int | None = None, index: int = 0,
                  supersample: int = 8) -> list[GlyphImage]:
    """Każdy znak do osobnego PNG (skala szarości) + ``glyphs.json`` z metrykami.

    ``size`` to rozmiar w pikselach (em), jak "Sampling Point Size" w TMP.
    Z ``sdf_spread`` obrazki są polem odległości z marginesem ``sdf_spread`` px
    (odpowiednik "Padding" w TMP); bez - zwykłą maską z wygładzaniem.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    # znak spoza fontu FreeType narysowałby jako .notdef - to nie jest glif do atlasu
    unique_chars = "".join(dict.fromkeys(chars))
    present = _present(font_path, index, unique_chars)
    skipped = [c for c in unique_chars if c not in present]
    chars = "".join(c for c in unique_chars if c in present)
    pad = sdf_spread or 0
    scale = supersample if sdf_spread else 1
    font = _font(font_path, size * scale, index)
    result = []
    for char in chars:
        cov, left, top = _mask(font, char)
        advance = font.getlength(char) / scale
        if sdf_spread:
            margin = pad * scale
            cov = np.pad(cov, margin)
            field = sdf(cov, spread=sdf_spread * scale)
            # próbkujemy środki pikseli docelowych
            h, w = (cov.shape[0] + scale - 1) // scale, (cov.shape[1] + scale - 1) // scale
            ys = np.minimum(np.arange(h) * scale + scale // 2, cov.shape[0] - 1)
            xs = np.minimum(np.arange(w) * scale + scale // 2, cov.shape[1] - 1)
            pixels = field[np.ix_(ys, xs)]
            bx, by = left / scale - pad, -top / scale + pad
        else:
            pixels, bx, by = cov, left, -top
        name = f"U+{ord(char):04X}.png"
        Image.fromarray((pixels * 255).round().astype(np.uint8), "L").save(out_dir / name)
        result.append(GlyphImage(char, name, pixels.shape[1], pixels.shape[0],
                                 round(bx), round(by), round(advance, 3), pad))
    meta = {"font": font_path.name, "size": size, "sdf_spread": sdf_spread,
            "glyphs": [asdict(r) for r in result], "skipped": "".join(skipped)}
    (out_dir / "glyphs.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), "utf-8")
    return result
