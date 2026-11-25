"""Wyszukiwanie fontów na dysku: wzorce do kalibracji i bliźniacze kroje.

Najlepszym źródłem brakującego ``ą`` jest ten sam krój w innej wersji -
gra często ma okrojoną kopię fontu, który w pełnej wersji leży w systemie
albo da się go pobrać. ``find_family`` szuka takiego bliźniaka.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from collections.abc import Iterable, Iterator
from pathlib import Path

from fontTools.ttLib import TTCollection, TTFont, TTLibError

FONT_SUFFIXES = {".ttf", ".otf", ".ttc", ".otc", ".woff", ".woff2"}


def system_font_dirs() -> list[Path]:
    home = Path.home()
    if sys.platform.startswith("win"):
        windir = Path(os.environ.get("WINDIR", r"C:\Windows"))
        local = Path(os.environ.get("LOCALAPPDATA", home / "AppData/Local"))
        dirs = [windir / "Fonts", local / "Microsoft/Windows/Fonts"]
    elif sys.platform == "darwin":
        dirs = [Path("/System/Library/Fonts"), Path("/Library/Fonts"), home / "Library/Fonts"]
    else:
        dirs = [Path("/usr/share/fonts"), Path("/usr/local/share/fonts"),
                home / ".fonts", home / ".local/share/fonts"]
    return [d for d in dirs if d.is_dir()]


def font_files(dirs: Iterable[str | os.PathLike]) -> Iterator[Path]:
    for root in dirs:
        root = Path(root)
        if root.is_file():
            yield root
            continue
        for path in sorted(root.rglob("*")):
            if path.suffix.lower() in FONT_SUFFIXES and path.is_file():
                yield path


def open_faces(path: Path, lazy: bool = True) -> list[TTFont]:
    try:
        if path.suffix.lower() in (".ttc", ".otc"):
            return list(TTCollection(str(path), lazy=lazy).fonts)
        return [TTFont(str(path), lazy=lazy)]
    except (TTLibError, OSError, ValueError, AssertionError):
        return []


def family_style(font: TTFont) -> tuple[str, str]:
    name = font["name"]
    family = name.getDebugName(16) or name.getDebugName(1) or ""
    style = name.getDebugName(17) or name.getDebugName(2) or ""
    return family.strip(), style.strip()


def has_real(font: TTFont, chars: str) -> bool:
    from .inspect import report
    return all(s.ok for s in report(font, chars))


def reference_fonts(dirs, chars: str, upright_only: bool = False,
                    use_cache: bool = True) -> list[TTFont]:
    """Po jednym foncie na (rodzina, styl), które mają prawdziwe ``chars``.

    Skan katalogu systemowego trwa ~10 s (otwarcie i sprawdzenie kilku tysięcy
    plików). Lista pasujących plików jest zapamiętywana w ``FontPL/.cache``,
    więc kolejne przebiegi (kalibracja, benchmark) startują wtedy od razu.
    """
    key = _cache_key(dirs, chars, upright_only)
    paths = _cached_paths(key) if use_cache else None
    if paths is None:
        paths = _scan_reference_paths(dirs, chars, upright_only)
        if use_cache:
            _save_cache(key, paths)
    out: list[TTFont] = []
    for path in paths:
        for font in open_faces(Path(path)):
            if usable(font, chars, upright_only):
                out.append(font)
    return out


def usable(font: TTFont, chars: str, upright_only: bool = False) -> bool:
    """Czy font nadaje się na wzorzec - i czy jest w stanie sprzed skanu.

    ``has_real`` nie tylko sprawdza, czy font ma znaki: wywołuje ``report()``,
    a ten rozładowuje tabelę ``glyf``. Bez tego font otwarty ponownie (np. z
    cache) ma inne kontury niż ten sam font odczytany ze skanu - różnica
    jednego punktu potrafi zostawić na styku sumy konturów cienką skrzepkę,
    a wtedy ``union`` traci pole i IoU wychodzi większe od 1.
    """
    try:
        if "fvar" in font or not has_real(font, chars):
            return False
        if upright_only and font["post"].italicAngle:
            return False
    except Exception:  # uszkodzone fonty pomijamy, to tylko wzorce
        return False
    return True


def _scan_reference_paths(dirs, chars: str, upright_only: bool) -> list[str]:
    seen: set[tuple[str, str]] = set()
    out: list[str] = []
    for path in font_files(dirs):
        faces = open_faces(path)
        try:
            for font in faces:
                if not usable(font, chars, upright_only):
                    continue
                try:
                    key = family_style(font)
                except Exception:
                    continue
                if key not in seen:
                    seen.add(key)
                    out.append(str(path))
        finally:
            for font in faces:
                font.close()
    return out


# --- podział korpusu: kalibracja vs sprawdzian ---------------------------------

# Rodziny o wspólnym rysunku: klon to nie jest niezależny krój. FreeSans to
# Nimbus Sans, FreeSerif to Nimbus Roman, warianty "Display"/"Narrow" to ten
# sam rysunek. Dzielimy korpus według linii rysunku, inaczej sprawdzian
# zawierałby kopie krojów, na których model był dopasowany.
_LINEAGE = (
    ("freesans", "nimbussans"), ("nimbussans", "nimbussans"),
    ("freeserif", "nimbusroman"), ("nimbusroman", "nimbusroman"),
    ("freemono", "nimbusmono"), ("nimbusmono", "nimbusmono"),
    ("notosansmono", "notomono"), ("notomono", "notomono"),
    ("notosans", "notosans"), ("notoserif", "notoserif"),
    ("dejavusansmono", "dejavusansmono"), ("dejavusans", "dejavusans"),
    ("dejavuserif", "dejavuserif"),
)
# Linie odłożone na sprawdzian (ok. 30% krojów, wszystkie trzy wiaderka stylu).
# Kalibracja ich nie widzi - liczby na nich mówią, jak modele uogólniają się
# na nieznane kroje, a nie jak dobrze zapamiętały korpus.
HOLDOUT = frozenset({"liberationsans", "liberationserif", "p052", "urwgothic",
                     "notoserif", "dejavusansmono", "z003"})


def lineage(font: TTFont) -> str:
    """Linia rysunku kroju (klony i warianty szerokości razem)."""
    family = _norm(family_style(font)[0])
    for prefix, line in _LINEAGE:
        if family.startswith(prefix):
            return line
    return family


def split_of(font: TTFont) -> str:
    """``test`` dla linii odłożonych na sprawdzian, inaczej ``train``."""
    return "test" if lineage(font) in HOLDOUT else "train"


def select(fonts: list[TTFont], split: str = "all") -> list[TTFont]:
    return fonts if split == "all" else [f for f in fonts if split_of(f) == split]


# --- cache listy fontów wzorcowych -------------------------------------------

CACHE_DIR = Path(__file__).resolve().parents[1] / ".cache"


def _cache_key(dirs, chars: str, upright_only: bool) -> str:
    raw = json.dumps([sorted(str(d) for d in dirs), chars, upright_only])
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:16]


def _cache_file(key: str) -> Path:
    return CACHE_DIR / f"corpus-{key}.json"


def _cached_paths(key: str) -> list[str] | None:
    """Lista plików z cache, o ile pliki się nie zmieniły od skanu."""
    path = _cache_file(key)
    try:
        data = json.loads(path.read_text("utf-8"))
    except (OSError, ValueError):
        return None
    out = []
    for entry in data:
        file = Path(entry["path"])
        try:
            stat = file.stat()
        except OSError:
            return None
        if stat.st_mtime_ns != entry["mtime"] or stat.st_size != entry["size"]:
            return None
        out.append(str(file))
    return out


def _save_cache(key: str, paths: list[str]) -> None:
    entries = []
    for path in paths:
        try:
            stat = Path(path).stat()
        except OSError:
            continue
        entries.append({"path": path, "mtime": stat.st_mtime_ns, "size": stat.st_size})
    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        _cache_file(key).write_text(json.dumps(entries), "utf-8")
    except OSError:
        pass  # cache to optymalizacja - jej brak nie może nic psuć


def _norm(text: str) -> str:
    return "".join(ch for ch in text.lower() if ch.isalnum())


def _faces_of(path: Path) -> list[list[str]]:
    out = []
    faces = open_faces(path)
    try:
        for face in faces:
            try:
                out.append(list(family_style(face)))
            except Exception:
                out.append(["", ""])
    finally:
        for face in faces:
            face.close()
    return out


def name_index(dirs) -> list[tuple[str, int, str, str]]:
    """(plik, indeks kroju, rodzina, styl) dla wszystkich fontów w ``dirs``.

    Czyta tylko tabelę ``name``. Wynik jest zapamiętany w ``FontPL/.cache``
    i odświeżany per plik (mtime i rozmiar) - bez ładowania konturów.
    """
    key = hashlib.sha1(json.dumps(sorted(str(d) for d in dirs)).encode("utf-8")).hexdigest()[:16]
    cache = CACHE_DIR / f"names-{key}.json"
    try:
        old = {e["path"]: e for e in json.loads(cache.read_text("utf-8"))}
    except (OSError, ValueError):
        old = {}
    entries, changed = [], False
    for path in font_files(dirs):
        try:
            stat = path.stat()
        except OSError:
            continue
        entry = old.get(str(path))
        if entry is None or entry["mtime"] != stat.st_mtime_ns or entry["size"] != stat.st_size:
            entry = {"path": str(path), "mtime": stat.st_mtime_ns, "size": stat.st_size,
                     "faces": _faces_of(path)}
            changed = True
        entries.append(entry)
    if changed or len(entries) != len(old):
        try:
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            cache.write_text(json.dumps(entries), "utf-8")
        except OSError:
            pass
    return [(e["path"], i, fam, sty) for e in entries for i, (fam, sty) in enumerate(e["faces"])]


def find_family(font: TTFont, chars: str, dirs=None) -> TTFont | None:
    """Ten sam krój i styl z kompletem ``chars`` - dokładne dopasowanie nazw.

    Najpierw dopasowanie po nazwach (indeks z cache), dopiero trafienia są
    otwierane i sprawdzane - bez ładowania wszystkich fontów systemu do pamięci.
    """
    family, style = map(_norm, family_style(font))
    if not family:
        return None
    for path, index, c_family, c_style in name_index(dirs or system_font_dirs()):
        if _norm(c_family) != family or _norm(c_style) != style:
            continue
        faces = open_faces(Path(path))
        matched = None
        try:
            if index < len(faces) and usable(faces[index], chars):
                matched = faces[index]
        finally:
            for face in faces:
                if face is not matched:
                    face.close()
        if matched is not None:
            return matched
    return None
