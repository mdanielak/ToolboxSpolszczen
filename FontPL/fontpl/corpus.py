"""Wyszukiwanie fontów na dysku: wzorce do kalibracji i bliźniacze kroje.

Najlepszym źródłem brakującego ``ą`` jest ten sam krój w innej wersji -
gra często ma okrojoną kopię fontu, który w pełnej wersji leży w systemie
albo da się go pobrać. ``find_family`` szuka takiego bliźniaka.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from collections.abc import Iterable, Iterator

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


def reference_fonts(dirs, chars: str, upright_only: bool = False) -> list[TTFont]:
    """Po jednym foncie na (rodzina, styl), które mają prawdziwe ``chars``."""
    seen: set[tuple[str, str]] = set()
    out: list[TTFont] = []
    for path in font_files(dirs):
        for font in open_faces(path):
            try:
                if "fvar" in font or not has_real(font, chars):
                    continue
                if upright_only and font["post"].italicAngle:
                    continue
                key = family_style(font)
            except Exception:  # uszkodzone fonty pomijamy, to tylko wzorce
                continue
            if key not in seen:
                seen.add(key)
                out.append(font)
    return out


def _norm(text: str) -> str:
    return "".join(ch for ch in text.lower() if ch.isalnum())


def find_family(font: TTFont, chars: str, dirs=None) -> TTFont | None:
    """Ten sam krój i styl z kompletem ``chars`` - dokładne dopasowanie nazw."""
    family, style = map(_norm, family_style(font))
    if not family:
        return None
    for candidate in reference_fonts(dirs or system_font_dirs(), chars):
        c_family, c_style = map(_norm, family_style(candidate))
        if c_family == family and c_style == style:
            return candidate
    return None
