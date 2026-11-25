"""Katalog Addressables po zmianie bundla: poprawne CRC i rozmiar (catalog.bin i catalog.json).

Unity sprawdza lokalne bundle wg ``m_Crc`` z katalogu; po zmianie bundla stare CRC
daje „CRC Mismatch … Will not load AssetBundle” (czarny ekran). Zamiast wyłączać
kontrolę, liczymy CRC tak jak Unity - **CRC32 rozpakowanych bloków UnityFS**
(potwierdzone na 40/40 bundlach Windblown, Addressables 2.x) - i najpierw
sprawdzamy, czy ta metoda odtwarza CRC oryginału z katalogu. Dopiero gdy nie
odtwarza, CRC jest zerowane (wyłączona kontrola) z ostrzeżeniem.

* ``catalog.bin`` (Addressables 2.x): po 32-znakowym hashu bundla leżą
  ``… CRC (u32 LE) | rozmiar (u32 LE)``; wpis rozpoznajemy po nazwie pliku w
  pobliżu i starym rozmiarze.
* ``catalog.json`` (1.x): ``m_ExtraDataString`` (base64, tekst UTF-16) z obiektami
  ``{"m_Hash":…,"m_Crc":…,"m_BundleName":…,"m_BundleSize":…}``. Liczby zmieniamy
  z zachowaniem długości (dopełnienie spacjami, poprawne w JSON) - przesunięcia
  w pozostałych danych katalogu nie zmieniają się.
"""

from __future__ import annotations

import base64
import json
import re
import struct
import zlib
from dataclasses import dataclass


def _decompress(raw: bytes, size: int, kind: int) -> bytes:
    if kind == 0:
        return raw
    from UnityPy.helpers import CompressionHelper as ch  # tylko dla skompresowanych danych
    if kind in (2, 3):
        return ch.decompress_lz4(raw, size)
    if kind == 1:
        return ch.decompress_lzma(raw)
    raise ValueError(f"nieznana kompresja bloku UnityFS: {kind}")


def bundle_crc(data: bytes) -> int:
    """CRC32 rozpakowanych bloków bundla UnityFS - wartość, którą zapisuje Unity."""
    pos = 0

    def cstring() -> bytes:
        nonlocal pos
        end = data.index(b"\0", pos)
        value, pos = data[pos:end], end + 1
        return value

    if cstring() != b"UnityFS":
        raise ValueError("to nie jest bundle UnityFS")
    version = struct.unpack_from(">I", data, pos)[0]
    pos += 4
    cstring()
    cstring()
    _size, info_csize, info_usize, flags = struct.unpack_from(">qIII", data, pos)
    pos += 20
    if version >= 7:
        pos = (pos + 15) // 16 * 16
    if flags & 0x80:  # BlocksInfoAtTheEnd
        info_raw = data[len(data) - info_csize:]
    else:
        info_raw = data[pos:pos + info_csize]
        pos += info_csize
    info = _decompress(info_raw, info_usize, flags & 0x3F)
    count = struct.unpack_from(">i", info, 16)[0]
    blocks = [struct.unpack_from(">IIH", info, 20 + i * 10) for i in range(count)]
    if flags & 0x200:  # BlockInfoNeedPaddingAtStart
        pos = (pos + 15) // 16 * 16
    crc = 0
    for usize, csize, bflags in blocks:
        crc = zlib.crc32(_decompress(data[pos:pos + csize], usize, bflags & 0x3F), crc)
        pos += csize
    return crc & 0xFFFFFFFF


@dataclass
class CatalogChange:
    bundle: str
    old_size: int
    new_size: int
    old_crc: int
    new_crc: int
    note: str = ""


def _new_crc(old: bytes, new: bytes, catalog_crc: int) -> tuple[int, str]:
    if catalog_crc == 0:
        return 0, "CRC wyłączone już w oryginale"
    if bundle_crc(old) == catalog_crc:
        return bundle_crc(new), "CRC przeliczone (metoda potwierdzona na oryginale)"
    return 0, "UWAGA: CRC oryginału nie dało się odtworzyć - kontrola CRC wyłączona (0)"


def update_catalog_bin(catalog: bytes, name: str, old: bytes, new: bytes) -> tuple[bytes, CatalogChange]:
    out = bytearray(catalog)
    hits = [m.start() for m in re.finditer(re.escape(struct.pack("<I", len(old))), catalog)
            if name.encode() in catalog[max(m.start() - 300, 0):m.start()]]
    if len(hits) != 1:
        raise ValueError(f"catalog.bin: wpis {name} nie jest jednoznaczny ({len(hits)} trafień)")
    size_at = hits[0]
    old_crc = struct.unpack_from("<I", catalog, size_at - 4)[0]
    crc, note = _new_crc(old, new, old_crc)
    struct.pack_into("<I", out, size_at - 4, crc)
    struct.pack_into("<I", out, size_at, len(new))
    return bytes(out), CatalogChange(name, len(old), len(new), old_crc, crc, note)


_ENTRY_START = '{"m_Hash":'.encode("utf-16-le")
_ENTRY_END = "}".encode("utf-16-le")
_FIELDS = re.compile(r'"m_Crc":(\d+),.*?"m_BundleName":"([^"]*)".*?"m_BundleSize":(\d+)')


def _json_entries(extra: bytes):
    """(start, end, tekst) obiektów AssetBundleRequestOptions zapisanych w UTF-16 w danych binarnych."""
    pos = extra.find(_ENTRY_START)
    while pos != -1:
        end = pos
        while True:  # koniec obiektu: "}" na tej samej parzystości bajtów
            end = extra.find(_ENTRY_END, end + 1)
            if end == -1 or (end - pos) % 2 == 0:
                break
        if end == -1:
            return
        end += len(_ENTRY_END)
        yield pos, end, extra[pos:end].decode("utf-16-le")
        pos = extra.find(_ENTRY_START, end)


def update_catalog_json(catalog: bytes, name: str, old: bytes, new: bytes) -> tuple[bytes, CatalogChange]:
    data = json.loads(catalog.decode("utf-8-sig"))
    extra = base64.b64decode(data["m_ExtraDataString"])
    stem = name.rsplit(".", 1)[0]
    found = []
    for start, end, text in _json_entries(extra):
        m = _FIELDS.search(text)
        if m and int(m.group(3)) == len(old):
            found.append((start, end, text, m))
    named = [f for f in found if f[3].group(2) == stem]
    found = named or found
    if len(found) != 1:
        raise ValueError(f"catalog.json: wpis {name} nie jest jednoznaczny ({len(found)} trafień)")
    start, end, entry, m = found[0]
    old_crc = int(m.group(1))
    crc, note = _new_crc(old, new, old_crc)

    def patch(value: int) -> str:
        out = entry.replace(f'"m_Crc":{old_crc},', f'"m_Crc":{value},', 1)
        return out.replace(f'"m_BundleSize":{len(old)}', f'"m_BundleSize":{len(new)}', 1)

    patched = patch(crc)
    if len(patched) <= len(entry):
        patched = patched[:-1] + " " * (len(entry) - len(patched)) + "}"   # ta sama długość, poprawny JSON
        extra = extra[:start] + patched.encode("utf-16-le") + extra[end:]
    elif (start >= 4 and struct.unpack_from("<I", extra, start - 4)[0] == (end - start)
            and "m_EntryDataString" in data):
        new_bytes = patched.encode("utf-16-le")
        delta = len(new_bytes) - (end - start)
        extra = extra[:start - 4] + struct.pack("<I", len(new_bytes)) + new_bytes + extra[end:]
        entry_data = bytearray(base64.b64decode(data["m_EntryDataString"]))
        if len(entry_data) >= 4:
            count = struct.unpack_from("<i", entry_data, 0)[0]
            for i in range(count):
                off = 4 + i * 28 + 16
                if off + 4 > len(entry_data):
                    break
                idx = struct.unpack_from("<i", entry_data, off)[0]
                if idx >= start:
                    struct.pack_into("<i", entry_data, off, idx + delta)
        data["m_EntryDataString"] = base64.b64encode(bytes(entry_data)).decode("ascii")
    else:
        if crc:
            # brak miejsca na dłuższe liczby: CRC 0 skraca wpis (kontrola wyłączona)
            crc, note = 0, "UWAGA: brak miejsca na nowe CRC - kontrola CRC wyłączona (0)"
            patched = patch(0)
        if len(patched) > len(entry):
            raise ValueError(f"catalog.json: nowy wpis {name} dłuższy od starego - wymaga przeliczenia przesunięć")
        patched = patched[:-1] + " " * (len(entry) - len(patched)) + "}"   # ta sama długość, poprawny JSON
        extra = extra[:start] + patched.encode("utf-16-le") + extra[end:]
    data["m_ExtraDataString"] = base64.b64encode(extra).decode("ascii")
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return text.encode("utf-8"), CatalogChange(name, len(old), len(new), old_crc, crc, note)


def update_catalog(catalog_name: str, catalog: bytes, name: str, old: bytes,
                   new: bytes) -> tuple[bytes, CatalogChange]:
    if catalog_name.endswith(".json"):
        return update_catalog_json(catalog, name, old, new)
    return update_catalog_bin(catalog, name, old, new)
