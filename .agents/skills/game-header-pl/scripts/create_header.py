#!/usr/bin/env python3
"""Kwadratowy header PL: flaga Polski obok tytułu gry, na kwadratowej grafice.

Dwa tryby wejścia:
- `--square` — kwadratowa grafika rozszerzona wcześniej przez AI (outpainting, bez flagi);
  skrypt tylko dokłada flagę.
- zwykły header (np. 616×353) — fallback bez AI: cały oryginał na środku, tło z tej samej
  grafiki powiększonej i rozmytej, miękkie przejście krawędzi.

Flagę ustawia `--flag-at X,Y,H` w pikselach gotowego kwadratu (lewy górny róg, wysokość ≈
wysokość wielkich liter tytułu) albo `--flag-after-title X0,Y0,X1,Y1` — prostokąt tytułu
w pikselach gotowego kwadratu; flaga staje tuż po prawej, wyrównana do środka napisu.
Tylko Pillow; gracz tego nie potrzebuje.
"""
import argparse
import re
import sys
import unicodedata
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
except ImportError:
    sys.exit('Brak Pillow: użyj istniejącego środowiska autora z Pillow (nie jest potrzebny u gracza).')

WHITE = (255, 255, 255)
RED = (220, 20, 60)
BORDER = (40, 40, 40)


def slug(title):
    plain = unicodedata.normalize('NFKD', title)
    plain = ''.join(c for c in plain if not unicodedata.combining(c))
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


def blur_square(img):
    """Fallback bez AI: cały oryginał na środku, tło = ta sama grafika rozmyta (bez twardej krawędzi)."""
    w, h = img.size
    size = max(w, h)
    scale = size / min(w, h)
    bg = img.resize((round(w * scale), round(h * scale)), Image.Resampling.LANCZOS)
    bx, by = (bg.width - size) // 2, (bg.height - size) // 2
    bg = bg.crop((bx, by, bx + size, by + size)).filter(ImageFilter.GaussianBlur(size / 36))
    bg = ImageEnhance.Brightness(bg).enhance(0.78)
    left, top = (size - w) // 2, (size - h) // 2
    # Miękkie wtopienie górnej i dolnej (lub bocznej) krawędzi oryginału w tło.
    feather = max(4, round(min(w, h) * 0.04))
    mask = Image.new('L', (w, h), 255)
    draw = ImageDraw.Draw(mask)
    for i in range(feather):
        value = round(255 * (i + 1) / (feather + 1))
        if h < size:
            draw.line((0, i, w, i), fill=value)
            draw.line((0, h - 1 - i, w, h - 1 - i), fill=value)
        if w < size:
            draw.line((i, 0, i, h), fill=value)
            draw.line((w - 1 - i, 0, w - 1 - i, h), fill=value)
    bg.paste(img, (left, top), mask)
    return bg, (left, top)


def draw_flag(canvas, x, y, height):
    """Flaga 8:5 (biały u góry, czerwony na dole), cienka ciemna obwódka, lekko zaokrąglona, z cieniem."""
    height = max(10, int(height))
    width = round(height * 8 / 5)
    radius = max(1, round(height * 0.08))
    border = max(1, round(height * 0.04))
    pad = round(height * 0.6)
    layer = Image.new('RGBA', (width + 2 * pad, height + 2 * pad), (0, 0, 0, 0))
    shadow = Image.new('L', layer.size, 0)
    ImageDraw.Draw(shadow).rounded_rectangle(
        (pad, pad + round(height * 0.06), pad + width, pad + height + round(height * 0.06)), radius, fill=120)
    shadow = shadow.filter(ImageFilter.GaussianBlur(max(1, height * 0.08)))
    layer.paste((0, 0, 0, 255), (0, 0), shadow)
    flag = Image.new('RGBA', (width, height), BORDER + (255,))
    d = ImageDraw.Draw(flag)
    inner = (border, border, width - 1 - border, height - 1 - border)
    half = border + (height - 2 * border) // 2
    d.rectangle((inner[0], inner[1], inner[2], half - 1), fill=WHITE + (255,))
    d.rectangle((inner[0], half, inner[2], inner[3]), fill=RED + (255,))
    mask = Image.new('L', (width, height), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, width - 1, height - 1), radius, fill=255)
    layer.paste(flag, (pad, pad), mask)
    out = canvas.convert('RGBA')
    out.alpha_composite(layer, (round(x) - pad, round(y) - pad))
    return out.convert('RGB'), (round(x), round(y), round(x) + width, round(y) + height)


def parse_numbers(text, count, name):
    try:
        values = [float(v) for v in text.split(',')]
    except ValueError:
        values = []
    if len(values) != count:
        raise ValueError(f'{name}: oczekiwano {count} liczb rozdzielonych przecinkami')
    return values


def create(source, title, dest, overwrite=False, side='right', square=False,
           flag_at=None, flag_after_title=None, original=None):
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
    original_rgb = rgb
    if original:
        with Image.open(original) as image:
            image.load()
            original_rgb = flatten(image)
    w, h = rgb.size
    if min(w, h) < 100:
        raise ValueError('Zbyt mała grafika źródłowa do czytelnego headera.')
    if square:
        if abs(w - h) > max(2, round(0.01 * max(w, h))):
            raise ValueError(f'--square wymaga kwadratowej grafiki, a jest {w}x{h}.')
        size = min(w, h)
        canvas = rgb.crop((0, 0, size, size))
    else:
        canvas, _ = blur_square(rgb)
        size = canvas.width
    if flag_after_title:
        x0, y0, x1, y1 = parse_numbers(flag_after_title, 4, '--flag-after-title')
        height = (y1 - y0) * 0.62
        fx, fy = x1 + height * 0.35, (y0 + y1) / 2 - height / 2
    elif flag_at:
        fx, fy, height = parse_numbers(flag_at, 3, '--flag-at')
    else:
        height = size * 0.07
        margin = size * 0.04
        fx = margin if side == 'left' else size - margin - height * 8 / 5
        fy = margin
    if fx < 0 or fy < 0 or fx + height * 8 / 5 > size or fy + height > size:
        raise ValueError('Flaga wychodzi poza grafikę — popraw współrzędne.')
    canvas, flag_box = draw_flag(canvas, fx, fy, height)
    o_tmp, pl_tmp = orig_path.with_suffix('.jpeg.part'), pl_path.with_suffix('.jpeg.part')
    try:
        original_rgb.save(o_tmp, format='JPEG', quality=95, subsampling=0)
        canvas.save(pl_tmp, format='JPEG', quality=95, subsampling=0)
        with Image.open(o_tmp) as check_src, Image.open(pl_tmp) as check_pl:
            assert check_pl.size == (size, size)
            assert check_src.format == check_pl.format == 'JPEG'
        o_tmp.replace(orig_path)
        pl_tmp.replace(pl_path)
    finally:
        o_tmp.unlink(missing_ok=True)
        pl_tmp.unlink(missing_ok=True)
    return orig_path, pl_path, original_rgb.size, (size, size), flag_box


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--source', required=True, help='Header gry albo kwadrat z AI (z --square)')
    parser.add_argument('--title', required=True, help='Tytuł gry do nazewnictwa plików')
    parser.add_argument('--output-dir', default='package')
    parser.add_argument('--square', action='store_true', help='Źródło jest już kwadratem (rozszerzonym przez AI)')
    parser.add_argument('--original', help='Oryginalny header do zapisu jako <Tytul>_header.jpeg (przy --square)')
    parser.add_argument('--flag-after-title', metavar='X0,Y0,X1,Y1', help='Prostokąt tytułu w gotowym kwadracie')
    parser.add_argument('--flag-at', metavar='X,Y,H', help='Lewy górny róg i wysokość flagi w gotowym kwadracie')
    parser.add_argument('--flag-side', choices=['left', 'right'], default='right', help='Bez współrzędnych: róg')
    parser.add_argument('--overwrite', action='store_true')
    a = parser.parse_args()
    try:
        o, pl, ow, pw, box = create(a.source, a.title, a.output_dir, a.overwrite, a.flag_side,
                                    a.square, a.flag_at, a.flag_after_title, a.original)
    except (OSError, ValueError) as e:
        parser.exit(2, f'BŁĄD: {e}\n')
    print(f'Oryginał: {o} ({ow[0]}x{ow[1]})')
    print(f'Wersja PL: {pl} ({pw[0]}x{pw[1]}), flaga w {box}')
    print('Obejrzyj wynik: flaga przy tytule, biały u góry, litery tytułu nienaruszone.')


if __name__ == '__main__':
    main()
