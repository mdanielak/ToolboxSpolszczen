#!/usr/bin/env python3
"""Kwadratowy header PL: flaga Polski obok tytułu gry, na kwadratowej grafice.

Dwa tryby wejścia:
- `--square` — kwadratowa grafika rozszerzona wcześniej przez AI (outpainting, bez flagi).
  Z `--original` skrypt ODSZUKUJE oryginał w kwadracie i wkleja z powrotem jego piksele
  (z miękką krawędzią): tytuł i postacie są identyczne z oryginałem, nawet jeśli generator
  je przerysował. AI zostają tylko nowe pasy. Gdy oryginału nie da się znaleźć, skrypt
  mówi to wprost (wtedy litery trzeba sprawdzić ręcznie).
- zwykły header (np. 616×353) — fallback bez AI: cały oryginał na środku, pasy dorobione
  z przedłużenia krawędzi sceny (odbicie + narastające rozmycie), bez szwów i bez
  powielonych postaci.

Flaga: `--flag-after-title X0,Y0,X1,Y1` — prostokąt tytułu w pikselach gotowego kwadratu;
przy tytule w kilku linijkach podaj `--title-lines N` (flaga stanie przy ostatniej linii,
w jej wysokości). Gdy po prawej nie ma miejsca, flaga staje po lewej. Ręcznie:
`--flag-at X,Y,H` (lewy górny róg i wysokość). `--check PLIK.png` zapisuje arkusz kontrolny.
Tylko Pillow; gracz tego nie potrzebuje.
"""
import argparse
import re
import shutil
import sys
import unicodedata
from pathlib import Path

try:
    from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageStat
except ImportError:
    sys.exit('Brak Pillow: użyj istniejącego środowiska autora z Pillow (nie jest potrzebny u gracza).')

WHITE = (255, 255, 255)
RED = (220, 20, 60)      # oficjalna czerwień flagi (#DC143C)
BORDER = (40, 40, 40)
FLAG_TO_LINE = 0.62      # wysokość flagi / wysokość linii tytułu (≈ wysokość wielkich liter)
GAP_TO_FLAG = 0.35       # odstęp od tytułu / wysokość flagi (≈ 1/3)
MATCH_MAX_DIFF = 22.0    # średnia różnica (0-255), powyżej której uznajemy, że oryginału nie ma
LANCZOS = Image.Resampling.LANCZOS
BOX = Image.Resampling.BOX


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


def feather_mask(size, feather, sides):
    """Maska 255 z liniowym zejściem do 0 na wskazanych bokach ('top', 'bottom', 'left', 'right')."""
    w, h = size
    mask = Image.new('L', (w, h), 255)
    draw = ImageDraw.Draw(mask)
    for i in range(feather):
        value = round(255 * (i + 1) / (feather + 1))
        if 'top' in sides:
            draw.line((0, i, w, i), fill=value)
        if 'bottom' in sides:
            draw.line((0, h - 1 - i, w, h - 1 - i), fill=value)
    if 'left' in sides or 'right' in sides:
        vertical = Image.new('L', (w, h), 255)
        vd = ImageDraw.Draw(vertical)
        for i in range(feather):
            value = round(255 * (i + 1) / (feather + 1))
            if 'left' in sides:
                vd.line((i, 0, i, h), fill=value)
            if 'right' in sides:
                vd.line((w - 1 - i, 0, w - 1 - i, h), fill=value)
        mask = ImageChops.multiply(mask, vertical)
    return mask


# --- fallback bez AI ---------------------------------------------------------------

def _band(img, edge, length, size):
    """Pas tła za krawędzią: odbity skrawek sceny, coraz bardziej rozmyty od szwu."""
    w, h = img.size
    vertical = edge in ('top', 'bottom')
    strip_len = max(8, round((h if vertical else w) * 0.10))
    box = {'top': (0, 0, w, strip_len), 'bottom': (0, h - strip_len, w, h),
           'left': (0, 0, strip_len, h), 'right': (w - strip_len, 0, w, h)}[edge]
    strip = img.crop(box).transpose(Image.Transpose.FLIP_TOP_BOTTOM if vertical
                                    else Image.Transpose.FLIP_LEFT_RIGHT)
    band_size = (w, length) if vertical else (length, h)
    near = strip.resize(band_size, LANCZOS).filter(ImageFilter.GaussianBlur(size / 300))
    far = strip.resize(band_size, LANCZOS).filter(ImageFilter.GaussianBlur(size / 14))
    far = ImageEnhance.Brightness(far).enhance(0.85)
    # 0 przy szwie (ostro, kolory jak w scenie) -> 255 przy krawędzi kwadratu (mocno rozmyte)
    ramp = Image.linear_gradient('L')  # 0 u góry -> 255 u dołu
    if not vertical:
        ramp = ramp.transpose(Image.Transpose.ROTATE_90)  # 0 po lewej -> 255 po prawej
    # szew leży u góry pasa dolnego i po lewej pasa prawego; dla pozostałych odwracamy
    if edge == 'top':
        ramp = ramp.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    elif edge == 'left':
        ramp = ramp.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return Image.composite(far, near, ramp.resize(band_size))


def extend_square(img):
    """Fallback bez AI: oryginał na środku, pasy z przedłużenia jego krawędzi."""
    w, h = img.size
    size = max(w, h)
    canvas = Image.new('RGB', (size, size))
    left, top = (size - w) // 2, (size - h) // 2
    if h < size:
        if top:
            canvas.paste(_band(img, 'top', top, size), (0, 0))
        bottom = size - h - top
        if bottom:
            canvas.paste(_band(img, 'bottom', bottom, size), (0, top + h))
    else:
        if left:
            canvas.paste(_band(img, 'left', left, size), (0, 0))
        right = size - w - left
        if right:
            canvas.paste(_band(img, 'right', right, size), (left + w, 0))
    # bez wtapiania: pas zaczyna się lustrzanym odbiciem krawędzi, więc szew jest ciągły,
    # a wtapianie mieszałoby oryginał z pustym płótnem pod nim (ciemna smuga)
    canvas.paste(img, (left, top))
    return canvas, (left, top)


# --- przywracanie oryginału w kwadracie z AI -------------------------------------------

def _diff(a, b):
    return ImageStat.Stat(ImageChops.difference(a, b)).mean[0]


def locate(original, square):
    """(x, y, skala, średnia różnica) oryginału w kwadracie AI albo None.

    Najpierw zgrubnie (kwadrat zmniejszony do 96 px, skale 0,80-1,20 względem wpisania
    oryginału w kwadrat), potem dokładnie przy pełnej rozdzielczości w otoczeniu wyniku.
    """
    size = square.width
    gray_sq = square.convert('L')
    gray_or = original.convert('L')
    fit = min(size / original.width, size / original.height)
    coarse = 96
    k = coarse / size
    small_sq = gray_sq.resize((coarse, coarse), BOX)
    best = None
    for step in range(21):
        scale = fit * (0.80 + 0.02 * step)
        w, h = round(original.width * scale * k), round(original.height * scale * k)
        if not (8 <= w <= coarse and 8 <= h <= coarse):
            continue
        probe = gray_or.resize((w, h), BOX)
        for y in range(coarse - h + 1):
            for x in range(coarse - w + 1):
                d = _diff(small_sq.crop((x, y, x + w, y + h)), probe)
                if best is None or d < best[3]:
                    best = (x / k, y / k, scale, d)
    if best is None:
        return None
    # dokładnie: skala ±2% co 0,25%, położenie co 4 px w zasięgu piksela zgrubnego, potem co 1 px
    bx, by, bscale, _ = best
    reach = int(1 / k) + 2
    stride = 4
    refined = None
    for step in range(-8, 9):
        scale = bscale * (1 + step * 0.0025)
        w, h = round(original.width * scale), round(original.height * scale)
        if w > size or h > size:
            continue
        probe = gray_or.resize((w, h), BOX)
        for dy in range(-reach, reach + 1, stride):
            for dx in range(-reach, reach + 1, stride):
                x, y = round(bx + dx), round(by + dy)
                if 0 <= x <= size - w and 0 <= y <= size - h:
                    d = _diff(gray_sq.crop((x, y, x + w, y + h)), probe)
                    if refined is None or d < refined[3]:
                        refined = (x, y, scale, d)
    if refined is None:
        return None
    x0, y0, scale, d = refined
    w, h = round(original.width * scale), round(original.height * scale)
    probe = gray_or.resize((w, h), BOX)
    for dy in range(-stride, stride + 1):
        for dx in range(-stride, stride + 1):
            x, y = x0 + dx, y0 + dy
            if 0 <= x <= size - w and 0 <= y <= size - h:
                dd = _diff(gray_sq.crop((x, y, x + w, y + h)), probe)
                if dd < d:
                    refined, d = (x, y, scale, dd), dd
    return refined


def restore_original(square, original):
    """Wkleja oryginał tam, gdzie AI go umieściło. Zwraca (obraz, opis) - opis None = brak."""
    found = locate(original, square)
    if found is None or found[3] > MATCH_MAX_DIFF:
        return square, None
    x, y, scale, d = found
    w, h = round(original.width * scale), round(original.height * scale)
    placed = original.resize((w, h), LANCZOS)
    size = square.width
    # miękko tylko tam, gdzie oryginał graniczy z dorobionym przez AI obszarem
    sides = [s for s, inside in (('top', y > 1), ('bottom', y + h < size - 1),
                                 ('left', x > 1), ('right', x + w < size - 1)) if inside]
    feather = max(4, round(min(w, h) * 0.03))
    out = square.copy()
    out.paste(placed, (x, y), feather_mask((w, h), feather, sides))
    return out, f'oryginał przywrócony w ({x},{y}) skala {scale:.3f}, różnica AI {d:.1f}/255'


# --- flaga -------------------------------------------------------------------------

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


def _fits(x, y, height, size):
    return x >= 0 and y >= 0 and x + height * 8 / 5 <= size and y + height <= size


def flag_position(size, flag_at=None, flag_after_title=None, title_lines=1, side='right'):
    """(x, y, wysokość) flagi. Przy tytule: po prawej ostatniej linii, a gdy brak miejsca - po lewej."""
    if flag_after_title:
        x0, y0, x1, y1 = parse_numbers(flag_after_title, 4, '--flag-after-title')
        if x1 <= x0 or y1 <= y0:
            raise ValueError('--flag-after-title: X1,Y1 muszą być większe od X0,Y0')
        line_h = (y1 - y0) / max(1, int(title_lines))
        height = line_h * FLAG_TO_LINE
        cy = y1 - line_h / 2  # środek OSTATNIEJ linii
        width = height * 8 / 5
        for fx in (x1 + height * GAP_TO_FLAG, x0 - height * GAP_TO_FLAG - width):
            if _fits(fx, cy - height / 2, height, size):
                return fx, cy - height / 2, height
        raise ValueError('Flaga nie mieści się ani po prawej, ani po lewej stronie tytułu — '
                         'podaj --flag-at X,Y,H.')
    if flag_at:
        fx, fy, height = parse_numbers(flag_at, 3, '--flag-at')
    else:
        height = size * 0.07
        margin = size * 0.04
        fx = margin if side == 'left' else size - margin - height * 8 / 5
        fy = margin
    if not _fits(fx, fy, height, size):
        raise ValueError('Flaga wychodzi poza grafikę — popraw współrzędne.')
    return fx, fy, height


def check_sheet(original, result, flag_box, out):
    """Arkusz kontrolny: oryginał i wynik obok siebie + powiększony obszar flagi i tytułu."""
    h = 420
    a = original.resize((round(original.width * h / original.height), h), LANCZOS)
    b = result.resize((h, h), LANCZOS)
    x0, y0, x1, y1 = flag_box
    pad = (y1 - y0) * 4
    crop = result.crop((max(0, x0 - pad * 3), max(0, y0 - pad), min(result.width, x1 + pad),
                        min(result.height, y1 + pad)))
    c = crop.resize((round(crop.width * h / crop.height), h), LANCZOS)
    sheet = Image.new('RGB', (a.width + b.width + c.width + 40, h + 20), (235, 235, 235))
    x = 10
    for part in (a, b, c):
        sheet.paste(part, (x, 10))
        x += part.width + 10
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)


def create(source, title, dest, overwrite=False, side='right', square=False,
           flag_at=None, flag_after_title=None, original=None, title_lines=1,
           restore=True, check=None, notes=None):
    """Tworzy <Tytul>_header.jpeg (oryginał) i <Tytul>_header_PL.jpeg (kwadrat z flagą).

    ``notes`` (lista) dostaje komunikaty do pokazania użytkownikowi.
    """
    notes = notes if notes is not None else []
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
    orig_file = Path(original) if original else src
    with Image.open(src) as image:
        image.load()
        rgb = flatten(image)
    with Image.open(orig_file) as image:
        image.load()
        orig_format = image.format
        original_rgb = flatten(image)
    w, h = rgb.size
    if min(w, h) < 100:
        raise ValueError('Zbyt mała grafika źródłowa do czytelnego headera.')
    if square:
        if abs(w - h) > max(2, round(0.01 * max(w, h))):
            raise ValueError(f'--square wymaga kwadratowej grafiki, a jest {w}x{h}.')
        size = min(w, h)
        canvas = rgb.crop((0, 0, size, size))
        if original and restore:
            canvas, info = restore_original(canvas, original_rgb)
            notes.append(info or 'UWAGA: nie znaleziono oryginału w kwadracie AI — tytuł i postacie '
                                 'NIE są chronione; porównaj litery ręcznie albo popraw prompt.')
    else:
        canvas, _ = extend_square(rgb)
        size = canvas.width
    fx, fy, height = flag_position(size, flag_at, flag_after_title, title_lines, side)
    canvas, flag_box = draw_flag(canvas, fx, fy, height)
    o_tmp, pl_tmp = orig_path.with_suffix('.jpeg.part'), pl_path.with_suffix('.jpeg.part')
    try:
        if orig_format == 'JPEG':
            shutil.copyfile(orig_file, o_tmp)  # oryginał bez ponownej kompresji
        else:
            original_rgb.save(o_tmp, format='JPEG', quality=95, subsampling=0)
            notes.append(f'oryginał był {orig_format}, zapisany jako JPEG q95')
        canvas.save(pl_tmp, format='JPEG', quality=95, subsampling=0)
        with Image.open(o_tmp) as check_src, Image.open(pl_tmp) as check_pl:
            assert check_pl.size == (size, size)
            assert check_src.format == check_pl.format == 'JPEG'
        o_tmp.replace(orig_path)
        pl_tmp.replace(pl_path)
    finally:
        o_tmp.unlink(missing_ok=True)
        pl_tmp.unlink(missing_ok=True)
    if check:
        check_sheet(original_rgb, canvas, flag_box, check)
        notes.append(f'arkusz kontrolny: {check}')
    return orig_path, pl_path, original_rgb.size, (size, size), flag_box


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--source', required=True, help='Header gry albo kwadrat z AI (z --square)')
    parser.add_argument('--title', required=True, help='Tytuł gry do nazewnictwa plików')
    parser.add_argument('--output-dir', default='package')
    parser.add_argument('--square', action='store_true', help='Źródło jest już kwadratem (rozszerzonym przez AI)')
    parser.add_argument('--original', help='Oryginalny header: zapisywany jako <Tytul>_header.jpeg i (z --square) '
                                           'wklejany z powrotem w kwadrat AI')
    parser.add_argument('--no-restore', action='store_true', help='Z --square: nie wklejaj oryginału')
    parser.add_argument('--flag-after-title', metavar='X0,Y0,X1,Y1', help='Prostokąt tytułu w gotowym kwadracie')
    parser.add_argument('--title-lines', type=int, default=1, help='Ile linii ma tytuł w tym prostokącie')
    parser.add_argument('--flag-at', metavar='X,Y,H', help='Lewy górny róg i wysokość flagi w gotowym kwadracie')
    parser.add_argument('--flag-side', choices=['left', 'right'], default='right', help='Bez współrzędnych: róg')
    parser.add_argument('--check', metavar='PLIK.png', help='Zapisz arkusz kontrolny (poza package/)')
    parser.add_argument('--overwrite', action='store_true')
    a = parser.parse_args()
    notes = []
    try:
        o, pl, ow, pw, box = create(a.source, a.title, a.output_dir, a.overwrite, a.flag_side,
                                    a.square, a.flag_at, a.flag_after_title, a.original,
                                    a.title_lines, not a.no_restore, a.check, notes)
    except (OSError, ValueError) as e:
        parser.exit(2, f'BŁĄD: {e}\n')
    print(f'Oryginał: {o} ({ow[0]}x{ow[1]})')
    print(f'Wersja PL: {pl} ({pw[0]}x{pw[1]}), flaga w {box}')
    for note in notes:
        print(note)
    print('Obejrzyj wynik: flaga przy tytule, biały u góry, litery tytułu nienaruszone.')


if __name__ == '__main__':
    main()
