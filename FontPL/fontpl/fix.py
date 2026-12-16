"""Naprawa pliku fontu: diagnoza, złożenie brakujących liter, zapis, kontrola."""

from __future__ import annotations

import io
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import TemporaryDirectory

from fontTools.ttLib import TTCollection, TTFont

from . import donors
from .compose import Built, Composer
from .corpus import family_style, find_family
from .inspect import GlyphStatus, report, status
from .polish import ALL, BY_CHAR, Mark, PolishLetter, parse_chars
from .profile import FontProfile
from .writer import GlyphWriter, check_writable

_DONOR_CHARS = "".join(c for pairs in (donors.ACUTE_PAIRS_LOWER, donors.ACUTE_PAIRS_UPPER,
                                        donors.DOT_PAIRS_LOWER, donors.DOT_PAIRS_UPPER,
                                        donors.OGONEK_PAIRS, donors.STROKE_PAIRS)
                       for c, _ in pairs)
_BITMAP_TABLES = ("EBDT", "EBLC", "CBDT", "CBLC", "sbix")


def composer_for(font: TTFont, todo: list[PolishLetter], options: Options,
                 twin: FontProfile | None = None) -> Composer:
    """Composer z opcji naprawy; wspólny dla fontu (fix_face) i atlasu TMP (tiles_from_atlas).

    Dawcą nie może być litera, którą font tylko udaje (np. ó -> o), ani litera, którą właśnie składamy.
    """
    skip = {s.char for s in report(font, _DONOR_CHARS) if not s.ok} | {letter.char for letter in todo}
    return Composer(FontProfile(font), skip, twin, drawn_accents=options.drawn_accents,
                    mirror_grave=options.mirror_grave, widen_l=options.widen_l,
                    drawn_ogoneks=options.rebuild_ogoneks, adaptive_marks=options.adaptive_marks)


def parse_instance(spec: str | None) -> dict[str, float] | None:
    """Parsuje opis instancji fontu zmiennego: ``None``, ``"default"`` albo ``"wght=700,wdth=100"``."""
    if spec is None:
        return None
    text = spec.strip()
    if not text or text.lower() == "default":
        return {}
    out: dict[str, float] = {}
    for raw in text.split(","):
        part = raw.strip()
        if not part:
            continue
        if "=" not in part:
            raise ValueError(f"niepoprawna oś instancji: {part!r} (oczekiwano oś=wartość)")
        tag, val = part.split("=", 1)
        tag = tag.strip()
        if not tag:
            raise ValueError(f"pusta nazwa osi w instancji: {part!r}")
        try:
            out[tag] = float(val)
        except ValueError as exc:
            raise ValueError(f"niepoprawna wartość osi {tag!r}: {val.strip()!r}") from exc
    return out


@dataclass
class FaceResult:
    name: str
    before: list[GlyphStatus]
    built: list[Built] = field(default_factory=list)
    skipped: list[tuple[str, str]] = field(default_factory=list)  # (znak, powód)
    warnings: list[str] = field(default_factory=list)
    transformed: bool = False

    @property
    def changed(self) -> bool:
        return bool(self.built) or self.transformed


@dataclass(frozen=True)
class Options:
    chars: str | None = None      # None = wszystkie 18
    replace: bool = False         # przebuduj także litery, które font już ma
    rebuild_ogoneks: bool = False  # przebuduj także wszystkie glify z ogonkiem (ąęĄĘ)
    twin_dirs: tuple[str, ...] | None = ()  # () = szukaj w systemie, None = nie szukaj
    drawn_accents: bool = False   # rysuj kreski od zera zamiast brać dawców z fontu
    mirror_grave: bool = True     # czy używać lustra grawisu (`) jako kreski
    widen_l: bool = False         # poszerz komórkę ł/Ł o wystającą poza obrys bazowy kreskę
    instance: dict[str, float] | None = None  # instancja fontu zmiennego, np. {"wght": 700.0}
    drop_bitmaps: bool = False    # usuń osadzone tabele bitmapowe (EBDT/CBDT/sbix)
    overwrite_unused: bool = False  # przy 65535 glifach nadpisz nieużywane sloty (np. PUA/CJK)
    lower_from_upper: bool = False  # w fontach bez a..z mapuj małe polskie litery na wielkie
    pixel_art: str = "auto"
    pixel_profiles: dict[str, str] | None = None
    adaptive_marks: bool = False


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
    todo = [letter for letter, s in zip(letters, before, strict=True)
            if options.replace or not s.ok or (options.rebuild_ogoneks and letter.mark is Mark.OGONEK)]
    want_instance = options.instance is not None and "fvar" in font
    want_drop = options.drop_bitmaps and any(tag in font for tag in _BITMAP_TABLES)
    if not todo and not want_instance and not want_drop:
        return result
    if want_instance:
        _instantiate_if_requested(font, options.instance)
        result.transformed = True
    if todo:
        check_writable(font)
        twin = _twin(font, todo, options)
        try:
            composer = composer_for(font, todo, options, twin)
            writer = GlyphWriter(font, overwrite_unused=options.overwrite_unused)
            if options.lower_from_upper:
                todo.sort(key=lambda letter: not letter.upper)
            built_names: dict[str, str] = {}

            for letter in todo:
                built = composer.build(letter)
                if built is None:
                    if options.lower_from_upper and not letter.upper:
                        upper_ch = letter.char.upper()
                        upper_glyph = built_names.get(upper_ch)
                        if upper_glyph is None:
                            upper_status = status(font, upper_ch)
                            if upper_status.ok:
                                upper_glyph = upper_status.glyph
                        if upper_glyph is None and upper_ch in BY_CHAR:
                            upper_built = composer.build(BY_CHAR[upper_ch])
                            if upper_built is not None:
                                upper_glyph = writer.add(BY_CHAR[upper_ch].glyph_name, upper_built.path,
                                                         upper_built.advance, upper_built.base_glyph,
                                                         detached_mark=upper_built.detached_mark)
                                writer.map(BY_CHAR[upper_ch].codepoint, upper_glyph)
                                built_names[upper_ch] = upper_glyph
                                result.built.append(upper_built)
                        if upper_glyph is not None and upper_glyph in font.getGlyphSet():
                            from . import geometry as g
                            writer.map(letter.codepoint, upper_glyph)
                            path = g.glyph_path(font.getGlyphSet(), upper_glyph)
                            adv = font["hmtx"].metrics[upper_glyph][0]
                            built_names[letter.char] = upper_glyph
                            result.built.append(Built(letter, path, adv, upper_glyph, "mapowanie", f"z {upper_ch}"))
                            continue
                    result.skipped.append((letter.char, f"font nie ma litery bazowej „{letter.base}”"))
                    continue
                name = writer.add(letter.glyph_name, built.path, built.advance, built.base_glyph,
                                  detached_mark=built.detached_mark)
                writer.map(letter.codepoint, name)
                built_names[letter.char] = name
                result.built.append(built)
            writer.finish()
        finally:
            if twin is not None:
                twin.font.close()
    if want_drop:
        for tag in _BITMAP_TABLES:
            if tag in font:
                del font[tag]
        result.transformed = True
    result.warnings.extend(_quality_warnings(font, result.built))
    return result


def _instantiate_if_requested(font: TTFont, instance: dict[str, float] | None) -> None:
    """Zamraża font zmienny (``fvar``) do instancji statycznej według podanych osi."""
    if "fvar" not in font or instance is None:
        return
    axes = {a.axisTag: a.defaultValue for a in font["fvar"].axes}
    unknown = [k for k in instance if k not in axes]
    if unknown:
        known = ", ".join(axes)
        raise ValueError(f"nieznane osie instancji: {', '.join(unknown)} (dostępne: {known})")
    axis_limits = {**axes, **instance}
    from fontTools.varLib.instancer import instantiateVariableFont

    # bez nazw z STAT każda instancja zostaje „Regular” i grubości gryzą się w składzie
    instantiateVariableFont(font, axis_limits, inplace=True, updateFontNames="STAT" in font)


def _twin(font: TTFont, todo: list[PolishLetter], options: Options) -> FontProfile | None:
    if options.twin_dirs is None:
        return None
    twin = find_family(font, "".join(letter.char for letter in todo), list(options.twin_dirs) or None)
    return FontProfile(twin) if twin is not None else None


def _quality_warnings(font: TTFont, built: list[Built]) -> list[str]:
    """Ostrzeżenia o przycięciu (descender/ascender), bitmapach i lustrze grawisu."""
    out = []
    os2, hhea = font.get("OS/2"), font["hhea"]
    win_descent = getattr(os2, "usWinDescent", 0) or 0
    win_ascent = getattr(os2, "usWinAscent", 0) or 0
    floor = max(-win_descent, hhea.descent) if (os2 and win_descent) else hhea.descent
    ceil = min(win_ascent, hhea.ascent) if (os2 and win_ascent) else hhea.ascent
    grave_chars = []
    for b in built:
        bounds = b.path.bounds
        if bounds is not None:
            bottom, top = bounds[1], bounds[3]
            if bottom < floor:
                out.append(f"{b.letter.char}: dół litery ({bottom:.0f}) jest poniżej descendera "
                           f"fontu ({floor}); silnik może go przyciąć")
            if top > ceil:
                out.append(f"{b.letter.char}: góra litery ({top:.0f}) jest powyżej ascendera "
                           f"fontu ({ceil}); silnik może ją przyciąć")
        if "lustro U+0060" in b.source:
            grave_chars.append(b.letter.char)
    bitmap_tables = [tag for tag in _BITMAP_TABLES if tag in font]
    if bitmap_tables:
        out.append(f"font zawiera osadzone bitmapy ({'/'.join(bitmap_tables)}) — w małych rozmiarach "
                   "stare litery mogą wyglądać inaczej niż dopisane kontury")
    if grave_chars:
        out.append(f"kreski złożone z lustra U+0060 ({''.join(grave_chars)}) — sprawdź podgląd, "
                   "czy nie wyglądają jak przecinek; w razie potrzeby użyj --bez-lustra-grawisu")
    return out


def fix_file(src: Path, dst: Path, options: Options = Options()) -> list[FaceResult]:
    fonts = load(src)
    try:
        results = [fix_face(font, options) for font in fonts]
        if src.resolve() == dst.resolve() and any(r.skipped for r in results):
            return results
        if not any(r.changed for r in results):
            return results
        dst.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=dst.parent, prefix=".fontpl-") as directory:
            candidate = Path(directory) / dst.name
            save(fonts, src, candidate)
            for font in fonts:
                font.close()
            fonts = []
            _verify(candidate, results, options)
            candidate.replace(dst)
    finally:
        for font in fonts:
            font.close()
    return results


def _verify(dst: Path, results: list[FaceResult], options: Options) -> None:
    """Zapisany plik otwieramy od nowa - nie ufamy stanowi w pamięci."""
    reopened = load(dst)
    try:
        wanted = options.chars or ALL
        for font, result in zip(reopened, results, strict=True):
            buf = io.BytesIO()
            font.save(buf)  # pełna kompilacja wszystkich tabel: wyłapie uszkodzenia
            bad = [s for s in report(font, wanted) if not s.ok]
            expected = {c for c, _ in result.skipped}
            if {s.char for s in bad} - expected:
                problems = ", ".join(f"{s.char}: {s.state.value}" + (f" ({s.detail})" if s.detail else "")
                                     for s in bad)
                raise RuntimeError(f"{dst.name}: po zapisie wadliwe litery w pliku tymczasowym: {problems}")
    finally:
        for font in reopened:
            font.close()
