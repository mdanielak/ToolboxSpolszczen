"""Polskie litery: z czego się składają i jak je rozpoznać w foncie."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Mark(str, Enum):
    ACUTE = "kreska"      # ć ń ó ś ź
    DOT = "kropka"        # ż
    OGONEK = "ogonek"     # ą ę
    STROKE = "przekreślenie"  # ł


@dataclass(frozen=True)
class PolishLetter:
    char: str
    base: str
    mark: Mark
    glyph_name: str  # nazwa wg Adobe Glyph List

    @property
    def upper(self) -> bool:
        return self.char.isupper()

    @property
    def codepoint(self) -> int:
        return ord(self.char)


def _letters() -> tuple[PolishLetter, ...]:
    table = [
        ("ą", "a", Mark.OGONEK, "aogonek"), ("ć", "c", Mark.ACUTE, "cacute"),
        ("ę", "e", Mark.OGONEK, "eogonek"), ("ł", "l", Mark.STROKE, "lslash"),
        ("ń", "n", Mark.ACUTE, "nacute"), ("ó", "o", Mark.ACUTE, "oacute"),
        ("ś", "s", Mark.ACUTE, "sacute"), ("ź", "z", Mark.ACUTE, "zacute"),
        ("ż", "z", Mark.DOT, "zdotaccent"),
    ]
    lower = [PolishLetter(*row) for row in table]
    upper = [PolishLetter(letter.char.upper(), letter.base.upper(), letter.mark,
                          letter.glyph_name[0].upper() + letter.glyph_name[1:]) for letter in lower]
    return tuple(lower + upper)


LETTERS: tuple[PolishLetter, ...] = _letters()
BY_CHAR: dict[str, PolishLetter] = {letter.char: letter for letter in LETTERS}
ALL = "".join(letter.char for letter in LETTERS)  # ąćęłńóśźżĄĆĘŁŃÓŚŹŻ
SAMPLE = "Zażółć gęślą jaźń. ZAŻÓŁĆ GĘŚLĄ JAŹŃ."


def parse_chars(text: str | None) -> list[PolishLetter]:
    """Litery do obsłużenia; ``None`` = wszystkie 18. Inne znaki to błąd."""
    if not text:
        return list(LETTERS)
    unknown = sorted({c for c in text if c not in BY_CHAR})
    if unknown:
        raise ValueError(f"to nie są polskie litery: {''.join(unknown)}")
    seen = dict.fromkeys(text)
    return [BY_CHAR[c] for c in seen]
