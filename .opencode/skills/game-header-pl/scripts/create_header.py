#!/usr/bin/env python3
"""Prepare source JPEG and square Polish header without changing source artwork.

Uses only Pillow. An AI image editor may be used separately, but is not required.
"""
import argparse
import math
import re
import sys
import unicodedata
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageStat
except ImportError:
    sys.exit('Brak Pillow: użyj istniejącego środowiska autora z Pillow (nie jest potrzebny u gracza).')


def slug(title):
    plain = unicodedata.normalize('NFKD', title)
    plain = ''.join(c for c in plain if not unicodedata.combining(c))
    # Transliteration of Polish ł, not decomposed by NFKD
    plain = plain.replace('ł', 'l').replace('Ł', 'L')
    result = re.sub('[^A-Za-z0-9]', '', plain)
    if not result:
        raise ValueError('Tytuł nie zawiera liter/cyfr do nazwy pliku.')
    return result


def flatten(im):
    if im.mode == 'RGB':
        return im.copy()
    im = im.convert('RGBA')
    out = Image.new('RGBA', im.size, (18, 18, 18, 255))
    out.alpha_composite(im)
    return out.convert('RGB')


def colour(im, box):
    sample = im.crop(box)
    return tuple(round(v) for v in ImageStat.Stat(sample).mean[:3])


def blend(c1, c2, amt):
    return tuple(max(0, min(255, int(a * (1 - amt) + b * amt))) for a, b in zip(c1, c2))


def background(original, size):
    """Create patterned, image-palette-derived background; never mirror/blur art."""
    w, h = original.size
    samples = [colour(original, (0, 0, w, max(1, h // 8))),
               colour(original, (0, h - max(1, h // 8), w, h)),
               colour(original, (0, 0, max(1, w // 8), h)),
               colour(original, (w - max(1, w // 8), 0, w, h))]
    mean = tuple(round(sum(c[i] for c in samples) / 4) for i in range(3))
    dark = blend(mean, (9, 13, 23), .35)
    light = blend(mean, (84, 92, 102), .26)
    lo = min(350, max(70, size // 4))
    small = Image.new('RGB', (lo, lo))
    pix = small.load()
    for y in range(lo):
        for x in range(lo):
            v = y / max(1, lo - 1)
            waves = (.5 + .27 * math.sin(2 * math.pi * (x / lo * 1.15 + v * .6))
                     + .09 * math.sin(2 * math.pi * (v * 2.7 - x / lo * 1.1)))
            c = blend(dark, light, max(.05, min(.93, waves)))
            # Subtle authored texture, not a blurred copy of the source artwork.
            grit = ((x * 73 + y * 127 + x * y * 11) % 13 - 6) / 7
            pix[x, y] = tuple(max(0, min(255, int(channel + grit))) for channel in c)
    return small.resize((size, size), Image.Resampling.BICUBIC)


def create(source, title, dest, overwrite=False, side='right'):
    src = Path(source)
    if not src.is_file():
        raise ValueError('Brak pliku źródłowego: ' + str(src))
    out = Path(dest)
    out.mkdir(parents=True, exist_ok=True)
    base = slug(title)
    orig_path = out / f'{base}_header.jpeg'
    pl_path = out / f'{base}_header_PL.jpeg'
    for file in (orig_path, pl_path):
        if file.exists() and not overwrite:
            raise ValueError(f'Plik już istnieje (nie nadpisuję): {file}. Użyj --overwrite po weryfikacji.')
    with Image.open(src) as image:
        image.load()
        rgb = flatten(image)
    w, h = rgb.size
    if min(w, h) < 100:
        raise ValueError('Zbyt mała grafika źródłowa do czytelnego headera.')
    # Preserve the full unscaled original. Always reserve clear padding for the flag.
    size = max(w, h)
    top_margin = (size - h) // 2
    flag_w = round(.10 * size)
    flag_h = round(flag_w * 5 / 8)
    margin = max(6, round(size * .014))
    if top_margin < flag_h + 2 * margin:
        size = math.ceil((h + 2 * margin) / (1 - .10 * 5 / 8 - .028))
        size = max(size, w + 2 * margin)
    size = int(size)
    flag_w = max(8, round(size * .10))
    flag_h = max(5, round(flag_w * 5 / 8))
    margin = max(6, round(size * .014))
    left, top = (size - w) // 2, (size - h) // 2
    if top < flag_h + margin:
        size = max(size, h + 2 * (flag_h + margin))
        left, top = (size - w) // 2, (size - h) // 2
    canvas = background(rgb, size)
    canvas.paste(rgb, (left, top))
    d = ImageDraw.Draw(canvas)
    # Flag in free upper margin, not over the original artwork/title.
    fx = (margin if side == 'left' else size - margin - flag_w)
    fy = max(margin, (top - flag_h) // 2)
    # Force flag into padding, or raise instead of obscuring original.
    if fy + flag_h > top or fx < 0 or fx + flag_w > size:
        raise ValueError('Brak bezpiecznego marginesu na flagę. Użyj większego obrazu.')
    d.rectangle((fx-1, fy-1, fx+flag_w, fy+flag_h), fill=(30, 30, 30))
    d.rectangle((fx, fy, fx+flag_w-1, fy+flag_h//2-1), fill=(255, 255, 255))
    d.rectangle((fx, fy+flag_h//2, fx+flag_w-1, fy+flag_h-1), fill=(220, 20, 60))
    # Only publish both files after both encodings are successful.
    o_tmp, pl_tmp = orig_path.with_suffix('.jpeg.part'), pl_path.with_suffix('.jpeg.part')
    try:
        rgb.save(o_tmp, format='JPEG', quality=95, subsampling=0)
        canvas.save(pl_tmp, format='JPEG', quality=95, subsampling=0)
        with Image.open(o_tmp) as check_src, Image.open(pl_tmp) as check_pl:
            assert check_src.size == (w, h) and check_pl.size == (size, size)
            assert check_src.format == check_pl.format == 'JPEG'
        o_tmp.replace(orig_path)
        pl_tmp.replace(pl_path)
    finally:
        o_tmp.unlink(missing_ok=True)
        pl_tmp.unlink(missing_ok=True)
    return orig_path, pl_path, (w, h), (size, size)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, help='Pobrany lub podany obraz z tytułem')
    parser.add_argument('--title', required=True, help='Tytuł gry do nazewnictwa')
    parser.add_argument('--output-dir', default='package')
    parser.add_argument('--flag-side', choices=['left', 'right'], default='right')
    parser.add_argument('--overwrite', action='store_true')
    a = parser.parse_args()
    try:
        o, pl, ow, pw = create(a.source, a.title, a.output_dir, a.overwrite, a.flag_side)
    except (OSError, ValueError) as e:
        parser.exit(2, f'BŁĄD: {e}\n')
    print(f'Oryginał: {o} ({ow[0]}x{ow[1]})')
    print(f'Wersja PL: {pl} ({pw[0]}x{pw[1]}, flaga 8:5)')
    print('Tło: kompozycja proceduralna Pillow, NIE outpainting AI; ocena wyglądu wymaga podglądu.')


if __name__ == '__main__':
    main()
