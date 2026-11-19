"""Naprawa pliku fontu: diagnoza, złożenie brakujących liter, zapis, kontrola."""

from __future__ import annotations

import io
from dataclasses import dataclass, field
from pathlib import Path

from fontTools.ttLib import TTCollection, TTFont

from . import donors
from .compose import Built, Composer
from .corpus import family_style, find_family
from .inspect import GlyphStatus, report
from .polish import ALL, PolishLetter, parse_chars
from .profile import FontProfile
from .writer import GlyphWriter, check_writable

_DONOR_CHARS = "".join(c for pairs in (donors.ACUTE_PAIRS_LOWER, donors.ACUTE_PAIRS_UPPER,
                                        donors.DOT_PAIRS_LOWER, donors.DOT_PAIRS_UPPER,
                                        donors.OGONEK_PAIRS, donors.STROKE_PAIRS)
                       for c, _ in pairs)


@dataclass
class FaceResult:
    name: str
    before: list[GlyphStatus]
    built: list[Built] = field(default_factory=list)
    skipped: list[tuple[str, str]] = field(default_factory=list)  # (znak, powód)
    warnings: list[str] = field(default_factory=list)

    @property
    def changed(self) -> bool:
        return bool(self.built)


@dataclass(frozen=True)
class Options:
    chars: str | None = None      # None = wszystkie 18
    replace: bool = False         # przebuduj także litery, które font już ma
    twin_dirs: tuple[str, ...] | None = ()  # () = szukaj w systemie, None = nie szukaj


def load(path: Path) -> list[TTFont]:
    if path.suffix.lower() in (".ttc", ".otc"):
        return list(TTCollection(str(path)).fonts)
    return [TTFont(str(path))]


def save(fonts: list[TTFont], src: Path, dst: Path) -> None:
    if src.suffix.lower() in (".ttc", ".otc"):
        collection = TTCollection()
        collection.fonts = fonts
        collection.save(str(dst))
    else:
        fonts[0].save(str(dst))  # flavor (woff/woff2) zostaje z oryginału


def fix_face(font: TTFont, options: Options = Options()) -> FaceResult:
    family, style = family_style(font)
    letters = parse_chars(options.chars)
    before = report(font, "".join(letter.char for letter in letters))
    result = FaceResult(f"{family} {style}".strip(), before)
    todo = [letter for letter, s in zip(letters, before, strict=True) if options.replace or not s.ok]
    if not todo:
        return result
    check_writable(font)

    profile = FontProfile(font)
    # dawcą nie może być litera, którą font tylko udaje (np. ó -> o)
    skip = {s.char for s in report(font, _DONOR_CHARS) if not s.ok} | {letter.char for letter in todo}
    twin = _twin(font, todo, options)
    composer = Composer(profile, skip, twin)
    writer = GlyphWriter(font)

    for letter in todo:
        built = composer.build(letter)
        if built is None:
            result.skipped.append((letter.char, f"font nie ma litery bazowej „{letter.base}”"))
            continue
        name = writer.add(letter.glyph_name, built.path, built.advance, built.base_glyph)
        writer.map(letter.codepoint, name)
        result.built.append(built)
    writer.finish()
    result.warnings.extend(_vertical_warnings(font, result.built))
    return result


def _twin(font: TTFont, todo: list[PolishLetter], options: Options) -> FontProfile | None:
    if options.twin_dirs is None:
        return None
    twin = find_family(font, "".join(letter.char for letter in todo), list(options.twin_dirs) or None)
    return FontProfile(twin) if twin is not None else None


def _vertical_warnings(font: TTFont, built: list[Built]) -> list[str]:
    """Ogonek poniżej descendera bywa w grach przycinany - mówimy o tym wprost."""
    out = []
    os2, hhea = font.get("OS/2"), font["hhea"]
    floor = max(-(getattr(os2, "usWinDescent", 0) or 0) if os2 else hhea.descent, hhea.descent)
    for b in built:
        bottom = b.path.bounds[1]
        if bottom < floor:
            out.append(f"{b.letter.char}: dół litery ({bottom:.0f}) jest poniżej descendera "
                       f"fontu ({floor}); silnik może go przyciąć")
    return out


def fix_file(src: Path, dst: Path, options: Options = Options()) -> list[FaceResult]:
    fonts = load(src)
    results = [fix_face(font, options) for font in fonts]
    if any(r.changed for r in results):
        dst.parent.mkdir(parents=True, exist_ok=True)
        save(fonts, src, dst)
        _verify(dst, results, options)
    return results


def _verify(dst: Path, results: list[FaceResult], options: Options) -> None:
    """Zapisany plik otwieramy od nowa - nie ufamy stanowi w pamięci."""
    reopened = load(dst)
    wanted = options.chars or ALL
    for font, result in zip(reopened, results, strict=True):
        buf = io.BytesIO()
        font.save(buf)  # pełna kompilacja wszystkich tabel: wyłapie uszkodzenia
        missing = [s.char for s in report(font, wanted) if not s.ok]
        expected = {c for c, _ in result.skipped}
        if set(missing) - expected:
            raise RuntimeError(f"{dst.name}: po zapisie nadal brak {''.join(missing)}")
