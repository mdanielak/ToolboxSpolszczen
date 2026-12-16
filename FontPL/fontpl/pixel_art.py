"""Małe bitmapy z obrysem. Współrzędne liczone od lewego górnego rogu."""

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from . import tmp_atlas as ta
from . import tmp_format as fmt

POLISH = "ąćęłńóśźżĄĆĘŁŃÓŚŹŻ"
BASES = dict(zip(POLISH, "acelnoszzACELNOSZZ", strict=True))
VOWELS = "ąęĄĘ"
STROKES = "łŁ"
DOTS = "żŻ"


def bright_mask(visible, brightness):
    """Keep the brightest ink, excluding the existing dark outline."""
    high = brightness[visible].max()
    return visible & (brightness >= high * 0.67)


def trim(array, visible):
    y, x = np.nonzero(visible)
    if not len(x):
        raise ValueError("Empty bitmap")
    left, top = int(x.min()), int(y.min())
    return array[top : int(y.max()) + 1, left : int(x.max()) + 1], left, top


def hook(core, char, thickness):
    """Zakotwicz w prawej nodze A/a lub na dolnym łuku e i belce E."""
    ys, xs = np.nonzero(core)
    width = int(xs.max() - xs.min() + 1)
    fraction = {"ą": 0.87, "Ą": 0.88, "ę": 0.68, "Ę": 0.81}[char]
    target = xs.min() + fraction * (width - 1)
    bottom = int(ys.max())
    candidates = (ys >= bottom - max(1, thickness)) & (xs >= (xs.min() + xs.max()) / 2)
    if not candidates.any():
        return ogonek(core)
    x, y = min(zip(xs[candidates], ys[candidates]), key=lambda pt: abs(pt[0] - target) + 2 * (bottom - pt[1]))
    depth = max(3, round((bottom - ys.min() + 1) * (0.20 if char.isupper() else 0.25)))
    bend = max(1, round(depth * 0.45))
    points = {(x, y + 1)}
    for row in range(1, depth + 1):
        offset = round(bend * (1 - (1 - row / depth) ** 3))
        for dx in range(thickness):
            points.add((x - offset + dx, y + row))
    for dy in range(thickness):
        points.update((col, y + depth - dy) for col in range(x - bend, x + 2))
    points.add((x + 1, y + depth - 1))
    return points


def ogonek(core):
    """Variant B, anchored to the last ink pixel of the foot."""
    yy, xx = np.nonzero(core)
    y = int(yy.max())
    x = int(xx[yy == y].max())
    return {(x - 1, y + 1), (x - 1, y + 2), (x, y + 2)}


def stroked_l(core, uppercase, adaptive=False):
    """Extend a shallow slash through the stem, above the foot of Ł."""
    rows, columns = np.nonzero(core)
    cap_top, cap_bottom = int(rows.min()), int(rows.max())
    y = cap_top + (cap_bottom - cap_top) * (4 if uppercase else 5) // 10
    stem_columns = np.flatnonzero(core[y])
    if not stem_columns.size:
        stem_columns = np.unique(columns)
    left, right = int(stem_columns.min()), int(stem_columns.max())
    arm = 3 if uppercase or cap_bottom - cap_top >= 13 else 2
    if adaptive:
        height = cap_bottom - cap_top + 1
        arm = max(2, round(height * 0.16))
        slope = 0.55 if uppercase else 0.62
        thickness = max(1, min(round(height * 0.13), round((right - left + 1) * 0.7)))
        center = (left + right) / 2
        return {
            (x, y - round((x - center) * slope) + dy - thickness // 2)
            for x in range(left - arm, right + arm + 1)
            for dy in range(thickness)
        }
    points = set()
    for i in range(1, arm + 1):
        rise = (i + 1) // 2
        points.update(((left - i, y + rise), (right + i, y - rise)))
        if i == 1 and right > left:
            points.update(((left - i, y), (right + i, y)))
    return points


def outline_points(points):
    return {(x + dx, y + dy) for x, y in points for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - points


def compose(base, visible, core, mark, border, fill_value, outline_value):
    """Place new ink and one-pixel contours in the original coordinate frame."""
    height, width = visible.shape
    occupied = mark | border
    left = min(0, min(x for x, _ in occupied))
    top = min(0, min(y for _, y in occupied))
    right = max(width, max(x for x, _ in occupied) + 1)
    bottom = max(height, max(y for _, y in occupied) + 1)
    result = np.zeros((bottom - top, right - left, *base.shape[2:]), dtype=base.dtype)
    for x, y in border:
        result[y - top, x - left] = outline_value
    region = result[-top : height - top, -left : width - left]
    region[visible] = base[visible]
    for x, y in mark:
        if not (0 <= x < width and 0 <= y < height and core[y, x]):
            result[y - top, x - left] = fill_value
    return result, left, top


def add_mark(
    base,
    visible,
    core,
    char,
    fill_value,
    outline_value,
    *,
    foot=None,
    shades=None,
    donor=None,
    outlined=True,
    adaptive=False,
    donor_colors=None,
):
    paint = {}
    if char in VOWELS:
        mask = core if foot is None else foot
        if adaptive:
            widths = core.sum(axis=1)
            thickness = max(1, min(round(len(core) / 8), round(np.median(widths[widths > 0]) / 3)))
            mark = hook(mask, char, thickness)
            if shades is not None:
                paint = {p: shades[1] if (p[0], p[1] + 1) not in mark else shades[2] for p in mark}
        else:
            mark = ogonek(mask)
        if shades is not None and not adaptive:
            edge, mid, light = shades
            x, y = max(mark)
            paint = {(x - 1, y - 1): light, (x - 1, y): mid, (x, y): light, (x, y - 1): edge, (x - 2, y): edge}
            mark = set(paint)
    elif char in STROKES:
        mark = stroked_l(core, char.isupper(), adaptive)
    else:
        dotted = char in DOTS
        if donor is None and dotted:
            donor = np.ones((2, 3) if shades is not None else (1, 2), dtype=bool)
        elif donor is None:
            donor = np.array(((0, 1, 1), (1, 0, 0)), dtype=bool)
        rows, columns = np.nonzero(core)
        yy, xx = np.nonzero(donor)
        dx = (int(columns.min()) + int(columns.max()) - donor.shape[1] + 1) // 2
        if adaptive:
            top = core[: int(rows.min()) + max(2, len(core) // 3)]
            top_x = np.nonzero(top)[1]
            center = (int(top_x.min()) + int(top_x.max())) / 2
            dx = round(center - (donor.shape[1] - 1) / 2)
        if not dotted:
            dx += 1
        dy = int(rows.min()) - donor.shape[0] - (2 if dotted and shades is None else 1)
        mark = {(dx + int(x), dy + int(y)) for x, y in zip(xx, yy, strict=True)}
        if dotted and donor_colors is not None:
            paint = {(x, y): donor_colors[y - dy, x - dx] for x, y in mark}
        elif dotted and shades is not None:
            # Same 3 x 2 footprint as the subtitle i, with a softer centre.
            edge, mid, light = shades
            paint = {(x, y): ((light if y == dy else mid) if x == dx + 1 else edge) for x, y in mark}
        elif not dotted and shades is not None:
            # Use two original subtitle tones for the short stroke.
            _, mid, light = shades
            paint = {(x, y): light if x == dx + 1 else mid for x, y in mark}
    result, left, top = compose(
        base, visible, core, mark, outline_points(mark) if outlined else set(), fill_value, outline_value
    )
    for (x, y), color in paint.items():
        if not (0 <= x < core.shape[1] and 0 <= y < core.shape[0] and core[y, x]):
            result[y - top, x - left] = color
    return result, left, top


def profiles(path):
    if not path:
        return None
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except OSError as exc:
        raise ValueError(f"Nie można wczytać profilu bitmap {path}: {exc}") from exc
    if not isinstance(data, dict) or any(v not in ("auto", "off", "A", "B", "C") for v in data.values()):
        raise ValueError("Profil bitmap wymaga obiektu JSON z nazwami assetów i wariantami auto/off/A/B/C")
    return data


def glyph_image(pages, glyph):
    page = pages[glyph.get("m_AtlasIndex", 0)]
    rect = glyph["m_GlyphRect"]
    x, w, h = rect["m_X"], rect["m_Width"], rect["m_Height"]
    y = len(page) - rect["m_Y"] - h
    return page[y : y + h, x : x + w]


def ink(image, rgb=None):
    visible = image[..., 3] > 0
    if not visible.any():
        raise ValueError("Pusta litera bazowa w atlasie")
    light = rgb if rgb is not None else image[..., :3] @ np.array([0.2126, 0.7152, 0.0722])
    if np.ptp(light[visible]) < 32:
        light = image[..., 3].astype(float)
    return visible, light, bright_mask(visible, light)


def accent(image, *, colors=False):
    """Oddziel górną kropkę lub kreskę od trzonu dawcy."""
    if not image[..., 3].any():
        return None
    _, _, mask = ink(image)
    rows = np.flatnonzero(mask.any(axis=1))
    gaps = np.flatnonzero(np.diff(rows) > 1)
    if not gaps.size:
        return None
    stop = rows[gaps[0]] + 1
    mark = mask[:stop]
    if colors:
        upper = image[:stop]
        rgb = upper[..., :3].astype(float)
        # Zachowaj także piksele półprzezroczyste i cieniowanie krawędzi kropki.
        mark = mark | ((upper[..., 3] > 0) & (rgb.max(axis=2) > rgb.max() * 0.2))
    mark, left, top = trim(mark, mark)
    if mark.shape[0] <= max(2, len(image) // 3) and mark.shape[1] <= max(3, len(image) // 2):
        if colors:
            return mark, image[top : top + len(mark), left : left + mark.shape[1]]
        return mark
    return None


def tiles(tree, pages, todo, variant, *, adaptive_marks=False):
    table = fmt.characters(tree)
    glyphs = fmt.glyphs(tree, len(pages[0]))
    pad = fmt.atlas_info(tree)[2]
    output, colors = [], {}
    donors_cache = {}
    bases = {}
    heights = [glyphs[table[ord(c)]]["m_GlyphRect"]["m_Height"] for c in "AELZ" if table.get(ord(c)) in glyphs]
    adaptive = adaptive_marks and max(heights, default=0) > 14
    patterns = {}
    for char in dict.fromkeys(todo):
        if char not in BASES or ord(BASES[char]) not in table:
            continue
        base = glyphs[table[ord(BASES[char])]]
        key = BASES[char]
        if key not in bases:
            image = glyph_image(pages, base)
            if not image[..., 3].any():
                continue
            rgb = image[..., :3] @ np.array([0.2126, 0.7152, 0.0722])
            bases[key] = image, rgb, *ink(image, rgb)
        image, rgb, visible, light, core = bases[key]
        border = visible & (rgb < rgb[visible].max() * 0.45)
        outlined = bool(border.any())
        if outlined:
            edge = image[border][rgb[border].argmin()]
        else:
            edge = np.zeros(4, dtype=np.uint8)
        fill = image[core][light[core].argmax()]
        donor = donor_colors = None
        if char in DOTS or (variant == "A" and char not in VOWELS + STROKES):
            donors = "i" if char in DOTS else ("ÓÉÁÚ" if char.isupper() else "óéáú")
            if donors not in donors_cache:
                donors_cache[donors] = None
                for candidate in donors:
                    if ord(candidate) in table:
                        source = glyph_image(pages, glyphs[table[ord(candidate)]])
                        pattern = accent(source, colors=char in DOTS and (variant == "A" or adaptive))
                        if pattern is not None:
                            donors_cache[donors] = pattern
                            break
            donor = donors_cache[donors]
            if isinstance(donor, tuple):
                donor, donor_colors = donor
        shades = None
        if variant == "C" and outlined:
            palette = image[visible & ~border]
            values = light[visible & ~border]
            shades = tuple(palette[np.abs(values - values.max() * v).argmin()] for v in (0.48, 0.67, 0.84))
            if char in DOTS and donor_colors is None:
                donor = None
        if adaptive and char not in DOTS + STROKES + VOWELS:
            if donor is None:
                donor = patterns.get(char.isupper())
                if donor is None:
                    cap = max(heights)
                    height = max(3, round(cap * (0.17 if char.isupper() else 0.16)))
                    weight = max(1, round(height * 0.45))
                    donor = np.zeros((height, height + weight - 1), dtype=bool)
                    for i in range(height):
                        donor[height - i - 1, i : i + weight] = True
                    patterns[char.isupper()] = donor
            values = light[core]
            fill = image[core][np.abs(values - values.mean()).argmin()]
        foot = visible & (light >= light[visible].max() * 0.60)
        result, left, top = add_mark(
            image,
            visible,
            core,
            char,
            fill,
            edge,
            foot=foot,
            shades=shades,
            donor=donor,
            outlined=outlined,
            adaptive=adaptive,
            donor_colors=donor_colors,
        )
        h, w = result.shape[:2]
        metrics = base["m_Metrics"].copy()
        bearing = metrics["m_HorizontalBearingX"] + left
        if char in STROKES:
            bearing = max(0, bearing)
        metrics.update(
            m_Width=float(w),
            m_Height=float(h),
            m_HorizontalBearingX=bearing,
            m_HorizontalBearingY=metrics["m_HorizontalBearingY"] - top,
            m_HorizontalAdvance=max(metrics["m_HorizontalAdvance"], bearing + w + int(char in STROKES)),
        )
        output.append(ta.Tile(char, np.pad(result[..., 3], pad) if pad else result[..., 3], w, h, metrics))
        colors[char] = result
    return output, colors


def rgba_atlas(tree, original, alpha, colors, added):
    """Przy wzroście atlasu TMP zachowuje współrzędne względem dolnej krawędzi."""
    result = np.full((*alpha.shape, 4), 255, dtype=np.uint8)
    result[-len(original) :, :, :3] = original[..., :3]
    previous = result[-len(original) :]
    previous[(original[..., 3] == 0) & (alpha[-len(original) :] != 0)] = 255
    result[..., 3] = alpha
    if colors:
        table = fmt.characters(tree)
        glyphs = fmt.glyphs(tree, len(result))
        for char in added:
            glyph = glyphs[table[ord(char)]]
            rect = glyph["m_GlyphRect"]
            x = rect["m_X"]
            y = len(result) - rect["m_Y"] - rect["m_Height"]
            result[y : y + rect["m_Height"], x : x + rect["m_Width"]] = colors[char]
    return result


def line(tree, pages, text, replacements=None):
    glyphs = fmt.glyphs(tree, len(pages[0]))
    table = fmt.characters(tree)
    entries = []
    pen = 2.0
    for char in text:
        if replacements and char in replacements:
            metrics, tile = replacements[char]
        elif ord(char) in table:
            glyph = glyphs[table[ord(char)]]
            metrics = glyph["m_Metrics"]
            tile = glyph_image(pages, glyph)
        else:
            pen += 5
            continue
        if tile.size:
            entries.append(
                (tile, round(pen + metrics["m_HorizontalBearingX"]), round(-metrics["m_HorizontalBearingY"]))
            )
        pen += metrics["m_HorizontalAdvance"]
    if not entries:
        raise ValueError("Brak znaków do podglądu")
    left = min(x for _, x, _ in entries)
    top = min(y for _, _, y in entries)
    width = max(x + tile.shape[1] for tile, x, _ in entries) - left
    height = max(y + len(tile) for tile, _, y in entries) - top
    image = Image.new("RGBA", (width, height), (112, 115, 123, 255))
    for tile, x, y in entries:
        image.alpha_composite(Image.fromarray(tile), (x - left, y - top))
    return image.convert("RGB")


def compare(assets, *, adaptive_marks=False):
    from .unity_tmp import atlas_images

    rows = []
    for asset in assets:
        if ta.atlas_render_mode(asset.tree) in ta.SDF_MODES:
            continue
        pages = [p[0] for p in atlas_images(asset, rgba=True)]
        original = line(asset.tree, pages, "a c e l n o s z   A C E L N O S Z")
        rows.append((f"{asset.name} / oryginal", [original]))
        for variant in "ABC":
            tree = asset.tree
            built, colors = tiles(tree, pages, POLISH, variant, adaptive_marks=adaptive_marks)
            if not built:
                continue
            replacements = {tile.char: (tile.metrics, colors[tile.char]) for tile in built}
            sample = [
                line(tree, pages, text, replacements)
                for text in ("Zażółć gęślą jaźń", "ą ć ę ł ń ó ś ź ż", "Ą Ć Ę Ł Ń Ó Ś Ź Ż")
            ]
            rows.append((f"{asset.name} / {variant}", sample))
    if not rows:
        raise ValueError("Brak pasujących bitmap TMP")
    width = max(440, max(img.width for _, samples in rows for img in samples) * 6 + 60)
    height = sum(42 + sum(img.height * 5 + 10 for img in samples) for _, samples in rows)
    sheet = Image.new("RGB", (width, height), (112, 115, 123))
    draw = ImageDraw.Draw(sheet)
    y = 0
    for name, samples in rows:
        draw.text((12, y + 6), name, fill="white")
        y += 32
        for img in samples:
            sheet.paste(img.resize((img.width * 5, img.height * 5), Image.Resampling.NEAREST), (12, y))
            sheet.paste(img, (width - img.width - 12, y))
            y += img.height * 5 + 10
        y += 10
    return sheet
