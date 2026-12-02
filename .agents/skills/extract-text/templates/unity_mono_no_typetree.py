#!/usr/bin/env python3
"""Tekst z gier Unity (Mono) BEZ typetree: generator typetree z DLL gry, a w zapasie parser CLI.

Kiedy: ``data.unity3d``/``*.assets`` nie mają zapisanego typetree (UnityPy
``read_typetree()`` rzuca błędami), więc pól MonoBehaviour nie da się odczytać
po nazwach. Układ pól bierzemy wtedy z DLL gry, bez ``Assembly.Load`` i bez
uruchamiania kodu gry:

1. ``TypeTreeGenerator`` z UnityPy (pakiet TypeTreeGeneratorAPI, ten sam co w FontPL)
   odtwarza typetree z ``Managed/*.dll`` - pola po nazwach, także TMP/UI.Text bez offsetów;
2. gdy generatora brak albo zawiedzie dla obiektu: statyczny parser metadanych .NET
   (tabele TypeDef/Field/CustomAttribute) i dekoder bajtów poniżej. Pochodzenie: Milki Delivery
(Unity 6), lekcja w ``game-recon/references/engines/cases/milki-delivery.md``.

    python unity_mono_no_typetree.py --data GAME_Data/data.unity3d \
        --dll GAME_Data/Managed/Assembly-CSharp.dll -o translation/ \
        [--skip-class SaveManager --skip-class ...] [--tmp-offset 56] [--uitext-offset 112]
        [--bez-generatora]   # tylko parser CLI, np. do porównania wyników

Wynik: ``raw_extracted.json`` (źródło, path_id, nazwa obiektu, ścieżka pola,
tekst) i ``us_strings.json`` (literały ze sterty ``#US``). To są KANDYDACI -
kwalifikacja (tekst gracza / techniczny) należy do etapu extract-text.

Ograniczenia parsera CLI (zapas): obsługiwane typy pól to prymitywy, string,
tablice/List<T>, struktury z tego samego DLL, PPtr i podstawowe typy UnityEngine;
reszta przerywa dekodowanie obiektu (licznik błędów w stdout). Offsety ``m_text``
w TextMeshProUGUI i UI.Text zależą od wersji Unity/TMP - domyślne są z Unity 6;
przy innej wersji sprawdź je na jednym znanym obiekcie (wynik powinien być
czytelnym tekstem). Wymaga ``UnityPy``.
"""

import argparse
import json
import struct
from collections import defaultdict
from pathlib import Path

# ---------------------------------------------------------------------------
# Statyczny parser metadanych CLI (.NET) dla Assembly-CSharp.dll
# ---------------------------------------------------------------------------
class CLIMetadata:
    def __init__(self, dll_path: Path):
        data = dll_path.read_bytes()
        self.data = data

        pe_off = struct.unpack_from("<I", data, 0x3C)[0]
        num_sec = struct.unpack_from("<H", data, pe_off + 6)[0]
        opt_size = struct.unpack_from("<H", data, pe_off + 20)[0]
        sec_off = pe_off + 24 + opt_size
        sections = [struct.unpack_from("<4I", data, sec_off + i * 40 + 8) for i in range(num_sec)]

        def rva_to_off(rva):
            for vs, va, rs, ra in sections:
                if va <= rva < va + max(vs, rs):
                    return ra + (rva - va)
            return None

        magic = struct.unpack_from("<H", data, pe_off + 24)[0]
        dd_off = pe_off + 24 + (96 if magic == 0x10B else 112)
        cli_off = rva_to_off(struct.unpack_from("<I", data, dd_off + 14 * 8)[0])
        meta_off = rva_to_off(struct.unpack_from("<I", data, cli_off + 8)[0])
        ver_len = (struct.unpack_from("<I", data, meta_off + 12)[0] + 3) & ~3
        streams_off = meta_off + 16 + ver_len + 2
        num_streams = struct.unpack_from("<H", data, streams_off)[0]
        pos = streams_off + 2
        streams = {}
        for _ in range(num_streams):
            soff, ssize = struct.unpack_from("<II", data, pos)
            pos += 8
            end = data.index(b"\x00", pos)
            name = data[pos:end].decode("ascii", "ignore")
            pos = (end + 1 + 3) & ~3
            streams[name] = (meta_off + soff, ssize)

        self.strings_off, _ = streams["#Strings"]
        self.blob_off, _ = streams["#Blob"]
        self.us_off, self.us_size = streams["#US"]
        t_off, _ = streams["#~"]

        heap_sizes = data[t_off + 6]
        valid = struct.unpack_from("<Q", data, t_off + 8)[0]
        self.rows = {}
        p = t_off + 24
        for i in range(64):
            if (valid >> i) & 1:
                self.rows[i] = struct.unpack_from("<I", data, p)[0]
                p += 4

        self.str_sz = 4 if (heap_sizes & 1) else 2
        self.guid_sz = 4 if (heap_sizes & 2) else 2
        self.blob_sz = 4 if (heap_sizes & 4) else 2

        def idx_sz(tbl):
            return 4 if self.rows.get(tbl, 0) >= 65536 else 2

        def coded_sz(tbls, bits):
            return 4 if max(self.rows.get(t, 0) for t in tbls) >= (1 << (16 - bits)) else 2

        t_sizes = {
            0: 2 + self.str_sz + 3 * self.guid_sz,
            1: coded_sz([0, 1, 26, 23], 2) + 2 * self.str_sz,
            2: 4 + 2 * self.str_sz + coded_sz([2, 1, 27], 2) + idx_sz(4) + idx_sz(6),
            3: idx_sz(4),
            4: 2 + self.str_sz + self.blob_sz,
            5: idx_sz(6),
            6: 4 + 2 + 2 + self.str_sz + self.blob_sz + idx_sz(8),
            7: idx_sz(8),
            8: 2 + 2 + self.str_sz,
            9: idx_sz(2) + coded_sz([2, 1, 27], 2),
            10: coded_sz([2, 1, 26, 6, 27], 3) + self.str_sz + self.blob_sz,
            11: 2 + coded_sz([4, 8, 23], 2) + self.blob_sz,
            12: coded_sz([0, 1, 2, 4, 6, 8, 9, 10, 11, 14, 17, 20, 23, 26, 27, 32, 35, 38, 39, 40, 42, 43, 44], 5) + coded_sz([6, 10], 3) + self.blob_sz,
        }
        self.offsets = {}
        for i in range(13):
            if i in self.rows:
                self.offsets[i] = p
                p += self.rows[i] * t_sizes[i]
        self.t_sizes = t_sizes
        self.idx_sz = idx_sz
        self.coded_sz = coded_sz

        self._parse_tables()

    def _u(self, off, sz):
        return struct.unpack_from("<I" if sz == 4 else "<H", self.data, off)[0]

    def _str(self, idx):
        end = self.data.index(b"\x00", self.strings_off + idx)
        return self.data[self.strings_off + idx : end].decode("utf-8", "replace")

    def _blob(self, idx):
        p = self.blob_off + idx
        b0 = self.data[p]
        if (b0 & 0x80) == 0:
            ln, off = b0, p + 1
        elif (b0 & 0xC0) == 0x80:
            ln, off = ((b0 & 0x3F) << 8) | self.data[p + 1], p + 2
        else:
            ln, off = ((b0 & 0x1F) << 24) | (self.data[p + 1] << 16) | (self.data[p + 2] << 8) | self.data[p + 3], p + 4
        return self.data[off : off + ln]

    def _parse_tables(self):
        # TypeRef (1)
        self.typerefs = {}
        rs_sz = self.coded_sz([0, 1, 26, 23], 2)
        for i in range(self.rows.get(1, 0)):
            o = self.offsets[1] + i * self.t_sizes[1]
            name = self._str(self._u(o + rs_sz, self.str_sz))
            ns = self._str(self._u(o + rs_sz + self.str_sz, self.str_sz))
            self.typerefs[i + 1] = (ns, name)

        # TypeDef (2)
        self.typedefs = {}
        self.name_to_td = {}
        ext_sz = self.coded_sz([2, 1, 27], 2)
        f_sz = self.idx_sz(4)
        for i in range(self.rows.get(2, 0)):
            o = self.offsets[2] + i * self.t_sizes[2]
            flags = self._u(o, 4)
            name = self._str(self._u(o + 4, self.str_sz))
            ns = self._str(self._u(o + 4 + self.str_sz, self.str_sz))
            ext = self._u(o + 4 + 2 * self.str_sz, ext_sz)
            flist = self._u(o + 4 + 2 * self.str_sz + ext_sz, f_sz)
            self.typedefs[i + 1] = {
                "flags": flags,
                "name": name,
                "ns": ns,
                "extends": ext,
                "flist": flist,
            }
            self.name_to_td[(ns, name)] = i + 1

        # Field (4)
        self.fields = {}
        for i in range(self.rows.get(4, 0)):
            o = self.offsets[4] + i * self.t_sizes[4]
            fflags = self._u(o, 2)
            fname = self._str(self._u(o + 2, self.str_sz))
            fblob = self._blob(self._u(o + 2 + self.str_sz, self.blob_sz))
            self.fields[i + 1] = (fflags, fname, fblob)

        # MemberRef (10) -> check SerializeField custom attributes
        # CustomAttribute (12): Parent (5 bits), Type (3 bits)
        self.serialize_fields = set()
        if 12 in self.rows and 10 in self.rows:
            mr_cls_sz = self.coded_sz([2, 1, 26, 6, 27], 3)
            mr_names = {}
            for i in range(self.rows[10]):
                o = self.offsets[10] + i * self.t_sizes[10]
                cls_tok = self._u(o, mr_cls_sz)
                tag = cls_tok & 7
                idx = cls_tok >> 3
                mname = self._str(self._u(o + mr_cls_sz, self.str_sz))
                if tag == 1 and idx in self.typerefs:
                    mr_names[i + 1] = (self.typerefs[idx], mname)

            p_sz = self.coded_sz([0, 1, 2, 4, 6, 8, 9, 10, 11, 14, 17, 20, 23, 26, 27, 32, 35, 38, 39, 40, 42, 43, 44], 5)
            t_sz = self.coded_sz([6, 10], 3)
            for i in range(self.rows[12]):
                o = self.offsets[12] + i * self.t_sizes[12]
                parent = self._u(o, p_sz)
                ctype = self._u(o + p_sz, t_sz)
                if (parent & 0x1F) == 1 and (ctype & 7) == 3:  # Field (tag 1), MemberRef (tag 3)
                    mr_idx = ctype >> 3
                    info = mr_names.get(mr_idx)
                    if info and info[0][1] == "SerializeField":
                        self.serialize_fields.add(parent >> 5)

    def get_base_td(self, td_idx):
        ext = self.typedefs[td_idx]["extends"]
        tag = ext & 3
        idx = ext >> 2
        if tag == 0 and idx in self.typedefs:
            return ("TypeDef", idx)
        if tag == 1 and idx in self.typerefs:
            return ("TypeRef", self.typerefs[idx])
        return None

    def is_enum(self, td_idx):
        b = self.get_base_td(td_idx)
        return b == ("TypeRef", ("System", "Enum"))

    def is_unity_object(self, td_idx):
        cur = td_idx
        seen = set()
        while cur and cur not in seen:
            seen.add(cur)
            b = self.get_base_td(cur)
            if not b:
                return False
            if b[0] == "TypeRef":
                ns, nm = b[1]
                return nm in ("MonoBehaviour", "ScriptableObject", "Object", "Component", "Behaviour")
            cur = b[1]
        return False

    def get_serialized_fields(self, td_idx):
        """Zwraca listę (field_name, type_sig) w kolejności serializacji Unity (baza -> pochodna)."""
        chain = []
        cur = td_idx
        while cur:
            chain.append(cur)
            b = self.get_base_td(cur)
            if b and b[0] == "TypeDef":
                cur = b[1]
            else:
                break
        chain.reverse()

        result = []
        for tdi in chain:
            td = self.typedefs[tdi]
            start_f = td["flist"]
            end_f = self.typedefs[tdi + 1]["flist"] if (tdi + 1) in self.typedefs else (len(self.fields) + 1)
            for fi in range(start_f, end_f):
                fflags, fname, fblob = self.fields[fi]
                if fflags & 0x0010:  # Static
                    continue
                if fflags & 0x0080:  # NotSerialized
                    continue
                if fflags & 0x0060:  # InitOnly (readonly) / Literal (const): Unity ich nie zapisuje
                    continue
                is_public = (fflags & 0x0007) == 0x0006
                if not is_public and fi not in self.serialize_fields:
                    continue
                result.append((fname, fblob))
        return result

    def extract_us_strings(self):
        p = self.us_off + 1
        end = self.us_off + self.us_size
        out = []
        while p < end:
            off = p - self.us_off
            b0 = self.data[p]
            if (b0 & 0x80) == 0:
                ln = b0; p += 1
            elif (b0 & 0xC0) == 0x80:
                ln = ((b0 & 0x3F) << 8) | self.data[p + 1]; p += 2
            else:
                ln = ((b0 & 0x1F) << 24) | (self.data[p + 1] << 16) | (self.data[p + 2] << 8) | self.data[p + 3]; p += 4
            if ln > 1:
                try:
                    s = self.data[p : p + ln - 1].decode("utf-16-le")
                    if any(c.isalpha() for c in s):
                        out.append((off, s))
                except Exception:
                    pass
            p += ln
        return out


# ---------------------------------------------------------------------------
# Dekoder sygnatur CLI i binarnego formatu Unity MonoBehaviour
# ---------------------------------------------------------------------------
def read_compressed_uint(buf, pos):
    b0 = buf[pos]
    if (b0 & 0x80) == 0:
        return b0, pos + 1
    if (b0 & 0xC0) == 0x80:
        return ((b0 & 0x3F) << 8) | buf[pos + 1], pos + 2
    return ((b0 & 0x1F) << 24) | (buf[pos + 1] << 16) | (buf[pos + 2] << 8) | buf[pos + 3], pos + 4


def parse_type_sig(sig, pos, cli: CLIMetadata):
    et = sig[pos]
    pos += 1
    if et in (0x02, 0x04, 0x05):  # bool, i1, u1
        return ("prim1", et), pos
    if et in (0x03, 0x06, 0x07):  # char, i2, u2
        return ("prim2", et), pos
    if et in (0x08, 0x09, 0x0C):  # i4, u4, r4
        return ("prim4", et), pos
    if et in (0x0A, 0x0B, 0x0D):  # i8, u8, r8
        return ("prim8", et), pos
    if et == 0x0E:  # string
        return ("string",), pos
    if et == 0x1D:  # SZARRAY
        elem, pos = parse_type_sig(sig, pos, cli)
        return ("array", elem), pos
    if et in (0x11, 0x12):  # VALUETYPE / CLASS
        tok, pos = read_compressed_uint(sig, pos)
        tag = tok & 3
        idx = tok >> 2
        if tag == 0:  # TypeDef
            if cli.is_enum(idx):
                return ("prim4", 0x08), pos
            if cli.is_unity_object(idx):
                return ("pptr",), pos
            return ("struct", idx), pos
        elif tag == 1:  # TypeRef
            ns, nm = cli.typerefs.get(idx, ("", ""))
            if nm in ("Vector2", "Vector2Int"):
                return ("bytes", 8), pos
            if nm in ("Vector3", "Vector3Int"):
                return ("bytes", 12), pos
            if nm in ("Vector4", "Quaternion", "Color", "Rect", "RectInt"):
                return ("bytes", 16), pos
            if nm == "Color32":
                return ("bytes", 4), pos
            if nm in ("Bounds", "BoundsInt"):
                return ("bytes", 24), pos
            if nm == "Matrix4x4":
                return ("bytes", 64), pos
            if nm in ("LayerMask", "KeyCode"):
                return ("prim4", 0x08), pos
            if et == 0x11:  # inna struktura/enum spoza DLL: rozmiar nieznany - błąd zamiast zgadywania
                return ("unknown_tr", ns, nm), pos
            if nm in ("Sprite", "AudioClip", "GameObject", "Transform", "RectTransform", "Animator", "TextMeshProUGUI", "TMP_Text", "Button", "Image"):
                return ("pptr",), pos
            if ns.startswith("UnityEngine"):
                return ("pptr",), pos
            return ("unknown_tr", ns, nm), pos
        return ("unknown_tok", tok), pos
    if et == 0x15:  # GENERICINST
        base_t, pos = parse_type_sig(sig, pos, cli)
        argc, pos = read_compressed_uint(sig, pos)
        args = []
        for _ in range(argc):
            a, pos = parse_type_sig(sig, pos, cli)
            args.append(a)
        if base_t[0] == "unknown_tr" and base_t[2] == "List`1":
            return ("array", args[0]), pos
        return ("generic", base_t, args), pos
    return ("unknown", et), pos


def read_unity_val(buf, pos, tdesc, cli: CLIMetadata, in_array: bool = False):
    kind = tdesc[0]
    if kind in ("prim1", "prim2"):
        size = 1 if kind == "prim1" else 2
        val = buf[pos] if size == 1 else struct.unpack_from("<H", buf, pos)[0]
        pos += size
        # Unity wyrównuje pole bool/byte/char/short do 4 B; elementy tablicy leżą ciasno.
        return val, pos if in_array else (pos + 3) & ~3, False
    if kind == "prim4":
        val = struct.unpack_from("<i", buf, pos)[0]
        return val, pos + 4, False
    if kind == "prim8":
        val = struct.unpack_from("<q", buf, pos)[0]
        return val, pos + 8, False
    if kind == "bytes":
        sz = tdesc[1]
        return None, pos + sz, False
    if kind == "pptr":
        return None, pos + 12, False
    if kind == "string":
        ln = struct.unpack_from("<i", buf, pos)[0]
        if ln < 0 or pos + 4 + ln > len(buf):
            raise ValueError(f"Bad string len {ln} at {pos}")
        s = buf[pos + 4 : pos + 4 + ln].decode("utf-8", "replace")
        pos = pos + 4 + ((ln + 3) & ~3)
        return s, pos, True
    if kind == "array":
        cnt = struct.unpack_from("<i", buf, pos)[0]
        if cnt < 0 or cnt > 100000:
            raise ValueError(f"Bad array cnt {cnt} at {pos}")
        pos += 4
        items = []
        for _ in range(cnt):
            v, pos, _ = read_unity_val(buf, pos, tdesc[1], cli, in_array=True)
            items.append(v)
        if tdesc[1][0] in ("prim1", "prim2"):
            pos = (pos + 3) & ~3
        return items, pos, True
    if kind == "struct":
        td_idx = tdesc[1]
        fields = cli.get_serialized_fields(td_idx)
        obj = {}
        for fn, fblob in fields:
            if not fblob or fblob[0] != 0x06:
                raise ValueError(f"Unexpected field signature blob: {fblob!r}")
            ft, _ = parse_type_sig(fblob, 1, cli)
            v, pos, aligned = read_unity_val(buf, pos, ft, cli)
            if v is not None and (isinstance(v, (str, list, dict))):
                obj[fn] = v
        pos = (pos + 3) & ~3
        return obj, pos, True
    raise ValueError(f"Unsupported type {tdesc}")


def collect_strings(val, prefix, out):
    if isinstance(val, str):
        if val.strip():
            out.append((prefix, val))
    elif isinstance(val, list):
        for i, item in enumerate(val):
            collect_strings(item, f"{prefix}[{i}]", out)
    elif isinstance(val, dict):
        for k, v in val.items():
            collect_strings(v, f"{prefix}.{k}", out)


DEFAULT_SKIP: set[str] = set()
# Nagłówek każdego MonoBehaviour w typetree: nie są to pola skryptu gry.
MB_HEADER = {"m_GameObject", "m_Enabled", "m_Script", "m_Name", "m_EditorHideFlags", "m_EditorClassIdentifier"}


def typetree_strings(tree: dict) -> list[tuple[str, str]]:
    """(ścieżka pola, tekst) z typetree MonoBehaviour, bez pól nagłówka."""
    found: list[tuple[str, str]] = []
    for key, value in tree.items():
        if key not in MB_HEADER:
            collect_strings(value, key, found)
    return found


def load_generator(env, data: Path):
    """Generator typetree z DLL gry albo (None, powód). Wymaga pakietu TypeTreeGeneratorAPI."""
    try:
        from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
    except ImportError:
        return None, "brak pakietu TypeTreeGeneratorAPI"
    data_dir = data if data.is_dir() else data.parent
    try:
        version = next(iter(env.objects)).assets_file.unity_version
        generator = TypeTreeGenerator(version)
        generator.load_local_game(str(data_dir.parent))
    except Exception as exc:  # np. IL2CPP albo nieobsługiwana wersja Unity
        return None, f"{type(exc).__name__}: {exc}"
    return generator, ""


def _read_len_string(raw, t_off):
    if t_off + 4 > len(raw):
        return None
    tlen = struct.unpack_from("<i", raw, t_off)[0]
    if 0 < tlen < 20000 and t_off + 4 + tlen <= len(raw):
        txt = raw[t_off + 4: t_off + 4 + tlen].decode("utf-8", "replace")
        return txt if txt.strip() else None
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--data", required=True, type=Path, help="data.unity3d, *.assets albo katalog *_Data")
    ap.add_argument("--dll", required=True, type=Path, action="append",
                    help="Managed/*.dll z klasami gry (można kilka; zwykle Assembly-CSharp.dll)")
    ap.add_argument("-o", "--out", required=True, type=Path)
    ap.add_argument("--skip-class", action="append", default=None,
                    help="klasa do pominięcia (powtarzalne, np. SaveManager, SoundDataObject)")
    ap.add_argument("--tmp-offset", type=int, default=56,
                    help="offset m_text w TextMeshProUGUI za nazwą obiektu (Unity 6: 56)")
    ap.add_argument("--uitext-offset", type=int, default=112,
                    help="offset m_Text w UI.Text za nazwą obiektu (Unity 6: 112)")
    ap.add_argument("--bez-generatora", action="store_true",
                    help="nie używaj TypeTreeGenerator; tylko parser CLI i offsety TMP/UI.Text")
    args = ap.parse_args()
    import UnityPy

    clis = {dll.stem: CLIMetadata(dll) for dll in args.dll}
    skip = set(args.skip_class) if args.skip_class is not None else DEFAULT_SKIP
    env = UnityPy.load(str(args.data))
    generator, why = (None, "wyłączony (--bez-generatora)") if args.bez_generatora else load_generator(env, args.data)
    if generator is not None:
        env.typetree_generator = generator
    print("Generator typetree: " + ("tak" if generator is not None else f"nie - {why}; parser CLI"))
    decoder = defaultdict(int)  # ile obiektów odczytał generator, a ile parser CLI

    def from_tree(obj):
        """Typetree obiektu z generatora albo None (wtedy zapasowa ścieżka)."""
        if generator is None:
            return None
        try:
            tree = obj.read_typetree()
        except Exception:
            return None
        decoder["generator"] += 1
        return tree

    script_map = {}
    for obj in env.objects:
        if obj.type.name == "MonoScript":
            d = obj.read()
            # shortcut: klucz to sam path_id (bez m_FileID); przy kilku plikach .assets może się
            # zdublować - wtedy rozwiązywać PPtr przez obj.assets_file.externals.
            script_map[obj.path_id] = (d.m_AssemblyName.removesuffix(".dll"), d.m_Namespace or "", d.m_ClassName)

    extracted = []
    errors = defaultdict(int)
    for obj in env.objects:
        if obj.type.name != "MonoBehaviour":
            continue
        raw = obj.get_raw_data()
        _fid, pid = struct.unpack_from("<iq", raw, 16)
        asm, ns, cls = script_map.get(pid, ("", "", ""))
        nlen = struct.unpack_from("<i", raw, 28)[0]
        if nlen < 0 or 32 + nlen > len(raw):
            continue
        obj_name = raw[32: 32 + nlen].decode("utf-8", "replace")
        off = 32 + ((nlen + 3) & ~3)

        def add(source, field, text, obj=obj, obj_name=obj_name):
            extracted.append({"source": source, "path_id": obj.path_id, "name": obj_name,
                              "field": field, "en": text})

        ui = {("Unity.TextMeshPro", "TextMeshProUGUI"): ("TextMeshProUGUI", "m_text", args.tmp_offset),
              ("UnityEngine.UI", "Text"): ("UnityEngine.UI.Text", "m_Text", args.uitext_offset)}.get((asm, cls))
        if ui:
            source, field, offset = ui
            tree = from_tree(obj)
            if tree is not None:
                txt = tree.get(field)
                txt = txt if isinstance(txt, str) and txt.strip() else None
            else:
                txt = _read_len_string(raw, off + offset)
            if txt:
                add(source, field, txt)
        elif asm in clis and cls not in skip:
            tree = from_tree(obj)
            if tree is not None:
                for fpath, s in typetree_strings(tree):
                    add(cls, fpath, s)
                continue
            cli = clis[asm]
            td_idx = cli.name_to_td.get((ns, cls))
            if not td_idx:
                continue
            decoder["parser CLI"] += 1
            pos = off
            try:
                for fn, fblob in cli.get_serialized_fields(td_idx):
                    ft, _ = parse_type_sig(fblob, 1, cli)
                    val, pos, _ = read_unity_val(raw, pos, ft, cli)
                    if val is not None:
                        found = []
                        collect_strings(val, fn, found)
                        for fpath, s in found:
                            add(cls, fpath, s)
            except Exception as e:  # nieobsługiwany typ pola: liczymy, idziemy dalej
                errors[f"{cls}: {e}"] += 1

    print(f"Kandydatów: {len(extracted)}; obiekty: " + (", ".join(f"{k} {v}" for k, v in decoder.items()) or "0"))
    by_src = defaultdict(int)
    for item in extracted:
        by_src[item["source"]] += 1
    for k, v in sorted(by_src.items(), key=lambda x: -x[1]):
        print(f"  {v:5d}  {k}")
    if errors:
        print("Błędy dekodowania (klasa: powód):")
        for k, v in sorted(errors.items())[:20]:
            print(f"  {v:4d}  {k}")

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "raw_extracted.json").write_text(
        json.dumps(extracted, ensure_ascii=False, indent=2), "utf-8")
    us = [{"dll": name, "offset": o, "text": s}
          for name, cli in clis.items() for o, s in cli.extract_us_strings()]
    (args.out / "us_strings.json").write_text(json.dumps(us, ensure_ascii=False, indent=2), "utf-8")
    print(f"Zapisano raw_extracted.json ({len(extracted)}) i us_strings.json ({len(us)})")


if __name__ == "__main__":
    main()
