"""Fonty całej gry Unity: rekonesans (``unity-fonty``) i naprawa (``unity-napraw``).

Rekonesans przegląda pliki główne (``*.assets``, ``level*``, ``data.unity3d``) jako jedno
środowisko (odwołania między plikami działają) oraz każdy bundle z ``StreamingAssets``
osobno. Znajduje:

* zasoby ``Font`` z osadzonym TTF/OTF (dynamiczne fonty Unity i źródła TMP) - z listą
  brakujących polskich liter,
* atlasy TextMeshPro (nowy format i stary ``m_glyphInfoList``) - tryb, rozmiar,
  font źródłowy, fallbacki, brakujące litery,
* liczbę komponentów tekstu (TextMeshPro, UI.Text), które używają danego fontu.

Pliki bez zapisanego typetree (częste w ``*.assets``) wymagają generatora typetree
z DLL gry (pakiet ``TypeTreeGeneratorAPI``); bez niego atlasy są wykrywane, ale nie
odczytywane. Wynik każdego pliku trafia do cache (mtime i rozmiar), więc ponowne
przejrzenie gry trwa sekundy.

Naprawa nigdy nie zapisuje do katalogu gry: zmienione pliki trafiają do katalogu
wyjściowego w tych samych ścieżkach względnych, razem z poprawionym katalogiem
Addressables, podglądami i raportem ``FONT-raport.md``.
"""

from __future__ import annotations

import gc
import hashlib
import io
import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .polish import ALL

CACHE_DIR = Path(__file__).resolve().parents[1] / ".cache"
TEXT_FIELDS = ("m_fontAsset", "m_Font")          # TMP_Text, UI.Text (w m_FontData)
# fonty innych alfabetów (CJK, tajski…) nie wyświetlają polskiego tekstu - domyślnie pomijane
OTHER_SCRIPT_CODES = re.compile(r"(?<![A-Z])(JP|KR|SC|TC|HK|CJK)(?![a-z])")      # NotoSansJP, Noto Sans SC
OTHER_SCRIPT_WORDS = re.compile(r"(?i)thai|arabic|hebrew|devanagari|cyrillic|japanese|korean|chinese|hangul")


def other_script(name: str) -> bool:
    return bool(OTHER_SCRIPT_CODES.search(name) or OTHER_SCRIPT_WORDS.search(name))


def _unitypy():
    try:
        import UnityPy
    except ImportError as exc:  # pragma: no cover
        raise SystemExit("brak UnityPy - użyj wspólnego .venv toolboxa (requirements-tools.txt)") from exc
    return UnityPy


_GENERATORS: dict = {}


def generator_for(data_dir: Path, unity_version: str):
    """Generator typetree z DLL gry albo ``None``.

    ``None`` gdy brak pakietu TypeTreeGeneratorAPI albo gdy nie obsługuje tej gry
    (np. metadanych IL2CPP nowszych niż obsługuje LibCpp2IL). Powód zostaje
    w ``GENERATOR_PROBLEMS`` - trafia do raportu; reszta naprawy działa dalej.
    """
    key = (str(data_dir), unity_version)
    if key in _GENERATORS:
        return _GENERATORS[key]
    gen = None
    try:
        from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
        gen = TypeTreeGenerator(unity_version)
        gen.load_local_game(str(data_dir.parent))
    except ImportError:
        gen = None
        GENERATOR_PROBLEMS[key] = "brak pakietu TypeTreeGeneratorAPI"
    except Exception as exc:
        gen = None
        GENERATOR_PROBLEMS[key] = f"generator typetree nie obsłużył tej gry ({type(exc).__name__}: {exc})"
    _GENERATORS[key] = gen
    return gen


GENERATOR_PROBLEMS: dict = {}


# --- pliki gry ----------------------------------------------------------------------

def main_files(data_dir: Path) -> list[Path]:
    out = []
    for p in sorted(data_dir.iterdir()):
        if not p.is_file():
            continue
        if (p.suffix == ".assets" or p.name.startswith("level") and not p.suffix
                or p.name in ("globalgamemanagers", "data.unity3d")):
            out.append(p)
    return out


def bundle_files(data_dir: Path) -> list[Path]:
    root = data_dir / "StreamingAssets"
    return sorted(root.rglob("*.bundle")) if root.is_dir() else []


def find_data_dir(path: Path) -> Path:
    path = Path(path)
    if path.name.endswith("_Data") and path.is_dir():
        return path
    found = sorted(p for p in path.iterdir() if p.is_dir() and p.name.endswith("_Data")) if path.is_dir() else []
    if not found:
        raise ValueError(f"{path}: nie znaleziono katalogu *_Data gry Unity")
    if len(found) > 1:  # np. wydanie Windows i Linux obok siebie - to różne dane
        raise ValueError(f"{path}: kilka katalogów danych ({', '.join(p.name for p in found)}) - podaj właściwy")
    return found[0]


# --- wyniki ----------------------------------------------------------------------------

@dataclass
class FontEntry:
    file: str
    path_id: int
    name: str
    size: int
    missing: str
    note: str = ""


@dataclass
class TmpEntry:
    file: str
    path_id: int
    name: str
    readable: bool
    old_format: bool = False
    dynamic: bool = False
    atlas: str = ""
    point_size: float = 0.0
    padding: int = 0
    render_mode: int = 0
    source_font: str = ""
    fallbacks: list[str] = field(default_factory=list)
    missing: str = ""
    users: int = 0
    texture_issue: str = ""


@dataclass
class Scan:
    data_dir: str
    unity_version: str = ""
    generator: bool = False
    fonts: list[FontEntry] = field(default_factory=list)
    tmp: list[TmpEntry] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


def _font_missing(raw: bytes, chars: str) -> tuple[str, str]:
    from fontTools.ttLib import TTFont

    from .inspect import report
    try:
        font = TTFont(io.BytesIO(raw), fontNumber=0) if raw[:4] == b"ttcf" else TTFont(io.BytesIO(raw))
    except Exception as exc:
        return chars, f"nieczytelny ({exc})"
    note = "font zmienny (fvar) - wymaga instancji" if "fvar" in font else ""
    return "".join(s.char for s in report(font, chars) if not s.ok), note


def _rel(path: Path, data_dir: Path) -> str:
    return path.relative_to(data_dir).as_posix()



def _container_of(obj, by_name: dict[str, Path], data_dir: Path) -> str:
    """Plik gry na dysku, w którym leży obiekt (dla data.unity3d - sam bundle, nie plik w środku)."""
    node = obj.assets_file
    while node is not None:
        name = Path(str(getattr(node, "name", "") or "")).name.casefold()
        if name in by_name:
            return _rel(by_name[name], data_dir)
        node = getattr(node, "parent", None)
    return obj.assets_file.name

def _class_name(obj) -> str:
    try:
        return obj.parse_monobehaviour_head().m_Script.deref_parse_as_object().m_ClassName
    except Exception:
        return ""


def _field_names(obj) -> set[str] | None:
    node = getattr(obj.serialized_type, "node", None) if obj.serialized_type else None
    return {c.m_Name for c in node.m_Children} if node is not None else None


def _dynamic_texture_issue(obj, tree: dict) -> str:
    """Sprawdza, czy dynamiczny atlas TMP ma teksturę, do której Unity może dopisywać glify."""
    if tree.get("m_AtlasPopulationMode") != 1:
        return ""
    from . import unity_tmp
    issues = []
    textures = tree.get("m_AtlasTextures") or []
    if textures:
        try:
            tex = unity_tmp._resolve(obj, textures[0]).read()
        except Exception:
            tex = None
        if tex is not None:
            if not getattr(tex, "m_IsReadable", True):
                issues.append("m_IsReadable=False")
            stream = getattr(tex, "m_StreamData", None)
            if stream is not None and getattr(stream, "path", ""):
                issues.append("tekstura w .resS")
    if not tree.get("m_IsMultiAtlasTexturesEnabled", 1):
        issues.append("MultiAtlas=0")
    return ", ".join(issues)


def _tmp_entry(tree: dict, file: str, path_id: int, chars: str, names: dict,
               texture_issue: str = "", obj=None, labels: dict[str, str] | None = None) -> TmpEntry:
    from . import tmp_atlas
    old = "m_glyphInfoList" in tree and "m_GlyphTable" not in tree
    if old:
        info = tree.get("m_fontInfo") or {}
        have = {g["id"] for g in tree.get("m_glyphInfoList") or []}
        settings = tree.get("fontCreationSettings") or {}
        return TmpEntry(file, path_id, tree.get("m_Name", "?"), True, old_format=True,
                        atlas=f"{int(info.get('AtlasWidth', 0))}x{int(info.get('AtlasHeight', 0))}",
                        point_size=float(info.get("PointSize", 0)), padding=int(info.get("Padding", 0)),
                        render_mode=int(settings.get("renderMode", 0)),
                        missing="".join(c for c in chars if ord(c) not in have),
                        fallbacks=[names.get(_key(file, p, obj, labels), "?")
                                   for p in tree.get("fallbackFontAssets") or []])
    have = tmp_atlas.characters(tree)
    source = tree.get("m_SourceFontFile") or {}
    return TmpEntry(file, path_id, tree.get("m_Name", "?"), True,
                    dynamic=tree.get("m_AtlasPopulationMode") == 1,
                    atlas=f"{tree.get('m_AtlasWidth')}x{tree.get('m_AtlasHeight')}",
                    point_size=float((tree.get("m_FaceInfo") or {}).get("m_PointSize", 0)),
                    padding=int(tree.get("m_AtlasPadding", 0)), render_mode=int(tree.get("m_AtlasRenderMode", 0)),
                    source_font=(names.get(_key(file, source, obj, labels), "")
                                 if source.get("m_PathID") else ""),
                    missing="".join(c for c in chars if ord(c) not in have),
                    fallbacks=[names.get(_key(file, p, obj, labels), "?")
                               for p in tree.get("m_FallbackFontAssetTable") or []],
                    texture_issue=texture_issue)


def _key(file: str, pptr: dict, obj=None, labels: dict[str, str] | None = None) -> str:
    """Klucz obiektu wskazywanego przez PPtr (ten sam lub zewnętrzny plik ze środowiska)."""
    fid = pptr.get("m_FileID", 0)
    if fid:
        if obj is not None:
            try:
                ext_entry = obj.assets_file.externals[fid - 1]
                ext = Path(str(getattr(ext_entry, "path", "") or getattr(ext_entry, "name", ""))).name.casefold()
            except (IndexError, AttributeError):
                ext = ""
            if ext:
                target = (labels or {}).get(ext, f"ext:{ext}")
                return f"{target}#{pptr.get('m_PathID')}"
        return f"ext{fid}#{pptr.get('m_PathID')}"
    return f"{file}#{pptr.get('m_PathID')}"


def _labels_of(env, file_of) -> dict[str, str]:
    labels: dict[str, str] = {}
    for obj in env.objects:
        name = Path(str(obj.assets_file.name)).name.casefold()
        if name not in labels:
            labels[name] = file_of(obj)
    return labels


def _scan_env(env, files_of, chars: str) -> tuple[list[FontEntry], list[TmpEntry], dict[str, int]]:
    """``files_of(obj)`` -> nazwa pliku w raporcie."""
    fonts, tmp, users = [], [], {}
    names: dict[str, str] = {}
    labels = _labels_of(env, files_of)   # nazwa pliku serializowanego -> plik na dysku (dla odwołań między plikami)
    pending = []
    for obj in env.objects:
        kind = obj.type.name
        if kind == "Font":
            font = obj.read()
            raw = bytes(font.m_FontData or b"")
            file = files_of(obj)
            names[f"{file}#{obj.path_id}"] = font.m_Name
            if raw:
                missing, note = _font_missing(raw, chars)
                fonts.append(FontEntry(file, obj.path_id, font.m_Name, len(raw), missing, note))
        elif kind == "MonoBehaviour":
            fields_ = _field_names(obj)
            if fields_ is not None:
                # atlas sprite'ów TMP też ma m_GlyphTable - font rozpoznaje m_CharacterTable + m_FaceInfo
                is_font = ({"m_GlyphTable", "m_CharacterTable", "m_FaceInfo"} <= fields_
                           or "m_glyphInfoList" in fields_)
                is_text = "m_fontAsset" in fields_ or "m_FontData" in fields_ and "m_Text" in fields_
            else:
                cls = _class_name(obj)
                is_font = cls in ("TMP_FontAsset", "TextMeshProFont")
                is_text = cls in ("TextMeshProUGUI", "TextMeshPro", "Text")
            if is_font or is_text:
                pending.append((obj, is_font))
    for obj, is_font in pending:
        file = files_of(obj)
        try:
            tree = obj.read_typetree()
        except Exception:
            tree = None
            donor = getattr(env, "fontpl_tmp_nodes", None)
            if is_font and donor is not None:
                try:  # struktura TMP z bundla tej gry; inna wersja TMP nie przejdzie kontroli długości
                    tree = obj.read_typetree(donor)
                except Exception:
                    tree = None
            if tree is None:
                if is_font:
                    try:
                        name = obj.parse_monobehaviour_head().m_Name
                    except Exception:
                        name = "?"
                    tmp.append(TmpEntry(file, obj.path_id, name, False))
                continue
        if is_font:
            names[f"{file}#{obj.path_id}"] = tree.get("m_Name", "?")
            tmp.append((tree, file, obj.path_id, _dynamic_texture_issue(obj, tree), obj))
        else:
            ref = tree.get("m_fontAsset") or (tree.get("m_FontData") or {}).get("m_Font") or {}
            if ref.get("m_PathID"):
                key = _key(file, ref, obj, labels)
                users[key] = users.get(key, 0) + 1
    out_tmp = [t if isinstance(t, TmpEntry) else _tmp_entry(t[0], t[1], t[2], chars, names, t[3], t[4], labels)
               for t in tmp]
    for t in out_tmp:
        t.users = users.get(f"{t.file}#{t.path_id}", 0)
    return fonts, out_tmp, users


def _cache_get(path: Path, chars: str):
    key = hashlib.sha1(f"{path}|{chars}|v2".encode()).hexdigest()[:20]
    cache = CACHE_DIR / f"unity-{key}.json"
    st = path.stat()
    try:
        data = json.loads(cache.read_text("utf-8"))
        if data["mtime"] == st.st_mtime_ns and data["size"] == st.st_size:
            return cache, data
    except (OSError, ValueError, KeyError):
        pass
    return cache, None


def tmp_donor_nodes(data_dir: Path):
    """Typetree font assetu TMP z bundla tej gry - dla plików .assets bez typetree."""
    UnityPy = _unitypy()
    for path in bundle_files(data_dir):
        _cache, data = _cache_get(path, ALL)
        if data is not None and not any(t.get("readable") for t in data["tmp"]):
            continue
        env = UnityPy.load(str(path))
        for obj in env.objects:
            if obj.type.name == "MonoBehaviour":
                names = _field_names(obj)
                if names and ({"m_GlyphTable", "m_CharacterTable", "m_FaceInfo"} <= names
                              or "m_glyphInfoList" in names):
                    return obj.serialized_type.node
        del env
    return None


def scan(target: Path, chars: str = ALL, bundles: bool = True, log=print) -> Scan:
    UnityPy = _unitypy()
    data_dir = find_data_dir(Path(target))
    result = Scan(str(data_dir))
    paths = bundle_files(data_dir) if bundles else []
    for i, path in enumerate(paths, 1):
        cache, data = _cache_get(path, chars)
        if data is None:
            env = UnityPy.load(str(path))
            rel = _rel(path, data_dir)
            fonts, tmp, _ = _scan_env(env, lambda _obj, rel=rel: rel, chars)
            data = {"mtime": path.stat().st_mtime_ns, "size": path.stat().st_size,
                    "fonts": [asdict(f) for f in fonts], "tmp": [asdict(t) for t in tmp]}
            try:
                CACHE_DIR.mkdir(parents=True, exist_ok=True)
                cache.write_text(json.dumps(data, ensure_ascii=False), "utf-8")
            except OSError:
                pass
            del env
            gc.collect()
            if i % 50 == 0:
                log(f"  bundle {i}/{len(paths)}")
        result.fonts += [FontEntry(**f) for f in data["fonts"]]
        result.tmp += [TmpEntry(**t) for t in data["tmp"]]
    mains = main_files(data_dir)
    if mains:
        env = UnityPy.load(*map(str, mains))
        result.unity_version = str(env.objects[0].assets_file.unity_version) if env.objects else ""
        gen = generator_for(data_dir, result.unity_version) if result.unity_version else None
        result.generator = gen is not None
        env.typetree_generator = gen
        if gen is None and bundles:
            env.fontpl_tmp_nodes = tmp_donor_nodes(data_dir)
        by_name = {p.name.casefold(): p for p in mains}

        def file_of(obj):
            return _container_of(obj, by_name, data_dir)

        fonts, tmp, _ = _scan_env(env, file_of, chars)
        result.fonts += fonts
        result.tmp += tmp
        del env
        gc.collect()
    if any(not t.readable for t in result.tmp):
        why = GENERATOR_PROBLEMS.get((str(data_dir), result.unity_version), "")
        result.notes.append("część atlasów TMP jest w plikach bez typetree i nie da się ich odczytać"
                            + (f": {why}" if why else ""))
    return result


def render_scan(scan_: Scan) -> str:
    lines = [f"Gra: {scan_.data_dir} (Unity {scan_.unity_version or '?'}; generator typetree: "
             f"{'tak' if scan_.generator else 'nie'})", ""]
    lines.append(f"FONTY Z OSADZONYM PLIKIEM ({len(scan_.fonts)})")
    for f in sorted(scan_.fonts, key=lambda f: (not f.missing, f.file, f.name)):
        state = "OK" if not f.missing else f"BRAKUJE {f.missing}"
        lines.append(f"  {state:28} {f.name} [{f.file} #{f.path_id}, {f.size // 1024} KB]"
                     + (f" - {f.note}" if f.note else ""))
    lines.append("")
    lines.append(f"ATLASY TEXTMESHPRO ({len(scan_.tmp)})")
    for t in sorted(scan_.tmp, key=lambda t: (-t.users, t.file, t.name)):
        if not t.readable:
            lines.append(f"  {'NIECZYTELNY':28} {t.name} [{t.file} #{t.path_id}] - brak typetree")
            continue
        state = "OK" if not t.missing else f"BRAKUJE {t.missing}"
        kind = "stary format" if t.old_format else ("dynamiczny" if t.dynamic else "statyczny")
        extra = []
        if t.source_font:
            extra.append(f"źródło: {t.source_font}")
        if t.fallbacks:
            extra.append("fallback: " + ", ".join(t.fallbacks))
        if t.texture_issue:
            extra.append("UWAGA atlas: " + t.texture_issue)
        lines.append(f"  {state:28} {t.name} [{t.file} #{t.path_id}] {kind}, atlas {t.atlas}, "
                     f"pt {t.point_size:g}, padding {t.padding}, użyć {t.users}"
                     + (" | " + "; ".join(extra) if extra else ""))
    for note in scan_.notes:
        lines += ["", "UWAGA: " + note]
    return "\n".join(lines)


# --- naprawa ------------------------------------------------------------------------------

@dataclass
class FixReport:
    files: list[str] = field(default_factory=list)          # zapisane pliki (ścieżki względem gry)
    fonts: list[str] = field(default_factory=list)          # opisy naprawionych fontów
    atlases: list[str] = field(default_factory=list)        # opisy uzupełnionych atlasów
    catalog: list[str] = field(default_factory=list)        # zmiany katalogu Addressables
    problems: list[str] = field(default_factory=list)       # czego nie dało się zrobić
    previews: list[str] = field(default_factory=list)
    font_pairs: list = field(default_factory=list, repr=False)   # (nazwa, TTF przed, TTF po) do podglądu
    readers: tuple = field(default=(None, None), repr=False)       # (generator typetree, struktura TMP z bundla)


def _fix_font_bytes(raw: bytes, chars: str, twin_dirs, font_options=None):
    """(bajty po naprawie, TTFont, opis) albo (None, TTFont, powód)."""
    from fontTools.ttLib import TTFont

    from .fix import Options, fix_face
    from .writer import FontWriteError
    font = TTFont(io.BytesIO(raw))
    opts = Options(
        chars=chars,
        twin_dirs=twin_dirs,
        drawn_accents=font_options.drawn_accents if font_options else False,
        mirror_grave=font_options.mirror_grave if font_options else True,
        widen_l=font_options.widen_l if font_options else False,
        instance=font_options.instance if font_options else None,
        drop_bitmaps=font_options.drop_bitmaps if font_options else False,
        overwrite_unused=font_options.overwrite_unused if font_options else False,
        lower_from_upper=font_options.lower_from_upper if font_options else False,
    )
    if "fvar" in font and opts.instance is None:
        return None, font, "font zmienny (fvar) - pominięty (użyj --instancja)"
    try:
        result = fix_face(font, opts)
    except (FontWriteError, ValueError) as exc:
        return None, font, str(exc)
    if not result.changed:
        return None, font, "bez zmian"
    buf = io.BytesIO()
    font.save(buf)
    data = buf.getvalue()
    sources = ", ".join(f"{b.letter.char}: {b.method}" for b in result.built)
    return data, TTFont(io.BytesIO(data)), sources


def _env_file_for(env, path: Path):
    wanted = path.name.casefold()
    for key, file in env.files.items():
        if Path(str(key)).name.casefold() == wanted:
            return file
    raise ValueError(f"{path.name}: plik nie jest załadowany")


def _save(env_file, path: Path) -> bytes:
    from .unity_tmp import BUNDLE_SIGNATURES
    if path.read_bytes()[:8].startswith(BUNDLE_SIGNATURES):
        return env_file.save(packer="lz4")
    return env_file.save()


def _wanted(name: str, only, skip) -> bool:
    if only:
        return any(o.casefold() in name.casefold() for o in only)
    if skip and any(x.casefold() in name.casefold() for x in skip):
        return False
    return not other_script(name)


def _norm(name: str) -> str:
    base = re.split(r"(?i)\s+sdf\b", name)[0]
    return "".join(c for c in base.casefold() if c.isalnum())


def font_matches_atlas(ttf, tree: dict, probe: str = "aenoH") -> bool:
    """Czy font daje te same metryki, co glify już obecne w atlasie (ta sama wersja kroju)."""
    from . import tmp_atlas
    have = tmp_atlas.characters(tree)
    glyphs = tmp_atlas._normalized_glyphs(tree, 0)
    _, _, pad, point_size, _, _ = tmp_atlas._atlas_info(tree)
    tiles = tmp_atlas.render_tiles(ttf, [c for c in probe if ord(c) in have],
                                   point_size, pad, tmp_atlas._render_mode(tree))
    if len(tiles) < 3:
        return False
    good = 0
    for tile in tiles:
        g = glyphs[have[ord(tile.char)]]
        adv = g["m_Metrics"]["m_HorizontalAdvance"]
        rect = g["m_GlyphRect"]
        if (abs(tile.metrics["m_HorizontalAdvance"] - adv) <= max(0.5, adv * 0.02)
                and abs(tile.rect_w - rect["m_Width"]) <= 1 and abs(tile.rect_h - rect["m_Height"]) <= 1):
            good += 1
    return good == len(tiles)


def _fix_dynamic_asset(asset, t: dict, touched: list | None = None) -> list[str]:
    """Naprawia teksturę i flagi dynamicznego atlasu TMP (``m_IsReadable``, ``.resS``, MultiAtlas)."""
    from . import unity_tmp
    fixed: list[str] = []
    if not t.get("m_IsMultiAtlasTexturesEnabled", 1):
        t["m_IsMultiAtlasTexturesEnabled"] = 1
        fixed.append("MultiAtlas=1")
    for pptr in t.get("m_AtlasTextures") or []:
        if not pptr or not pptr.get("m_PathID"):
            continue
        try:
            tex_obj = unity_tmp._resolve(asset.obj, pptr)
        except ValueError:
            continue
        tex = tex_obj.read()
        stream = getattr(tex, "m_StreamData", None)
        has_stream = bool(stream is not None and getattr(stream, "path", ""))
        need_readable = not getattr(tex, "m_IsReadable", True)
        if not (has_stream or need_readable):
            continue
        img = tex.image
        if stream is not None:
            stream.path, stream.offset, stream.size = "", 0, 0
        tex.m_IsReadable = True
        tex.set_image(img, target_format=tex.m_TextureFormat)
        tex.save()
        if touched is not None:
            touched.append(tex_obj)
        if need_readable:
            fixed.append("m_IsReadable=True")
        if has_stream:
            fixed.append(".resS inline")
    if fixed:
        if asset.nodes is not None:
            asset.obj.save_typetree(t, asset.nodes)
        else:
            asset.obj.save_typetree(t)
        if touched is not None:
            touched.append(asset.obj)
    return fixed


def _fix_env(env, file_of, todo_files: set[str], chars: str, twin_dirs, report: FixReport,
             only=(), skip=(), library=None, fix_dynamic: bool = False,
             font_options=None) -> set[str]:
    """Naprawia fonty i atlasy w plikach ``todo_files`` środowiska. Zwraca zmienione pliki."""
    from . import unity_tmp
    changed: set[str] = set()
    labels = _labels_of(env, file_of)
    fixed_fonts: dict[str, object] = {}     # klucz pliku#path_id -> TTFont (po naprawie albo kompletny)
    for obj in env.objects:
        if obj.type.name != "Font" or file_of(obj) not in todo_files:
            continue
        font = obj.read()
        raw = bytes(font.m_FontData or b"")
        if not raw:
            continue
        missing, _note = _font_missing(raw, chars)
        key = f"{file_of(obj)}#{obj.path_id}"
        if missing and not _wanted(font.m_Name, only, skip):
            report.problems.append(f"{font.m_Name} [{file_of(obj)}]: pominięty (inny alfabet lub --pomin)")
            missing = ""
        if not missing:
            from fontTools.ttLib import TTFont
            fixed_fonts[key] = TTFont(io.BytesIO(raw))
            fixed_fonts[key].fontpl_fixed = False
            continue
        data, ttf, info = _fix_font_bytes(raw, missing, twin_dirs, font_options=font_options)
        if data is None:
            report.problems.append(f"{font.m_Name} [{file_of(obj)}]: {info}")
            continue
        font.m_FontData = list(data)
        font.save()
        fixed_fonts[key] = ttf
        ttf.fontpl_fixed = True
        if library is not None:
            library[_norm(font.m_Name)] = ttf
        report.font_pairs.append((font.m_Name, raw, data))
        changed.add(file_of(obj))
        report.fonts.append(f"{font.m_Name} [{file_of(obj)}]: dorobiono {missing} ({info})")
    for asset in unity_tmp.font_assets(env):
        file = file_of(asset.obj)
        if file not in todo_files:
            continue
        if not _wanted(asset.name, only, skip):
            if asset.missing(chars):
                report.problems.append(f"{asset.name} [{file}]: pominięty (inny alfabet lub --pomin)")
            continue
        t = asset.tree
        missing = asset.missing(chars)
        source = t.get("m_SourceFontFile") or {}
        src_key = _key(file, source, asset.obj, labels) if source.get("m_PathID") else ""
        ttf = fixed_fonts.get(src_key) if src_key else None
        if ttf is None and src_key:
            try:
                src_obj = unity_tmp._resolve(asset.obj, source)
            except ValueError:
                src_obj = None
            if src_obj is not None and src_obj.type.name == "Font":
                src_font = src_obj.read()
                src_raw = bytes(src_font.m_FontData or b"")
                if src_raw:
                    src_missing, src_note = _font_missing(src_raw, chars)
                    if not src_missing and not src_note:
                        from fontTools.ttLib import TTFont
                        ttf = (TTFont(io.BytesIO(src_raw), fontNumber=0)
                               if src_raw[:4] == b"ttcf" else TTFont(io.BytesIO(src_raw)))
                        ttf.fontpl_fixed = False
                        fixed_fonts[src_key] = ttf
        if t.get("m_AtlasPopulationMode") == 1:  # dynamiczny: litery dorysuje runtime z fontu źródłowego
            tex_issue = _dynamic_texture_issue(asset.obj, t)
            if tex_issue and fix_dynamic:
                touched_dyn: list = []
                applied = _fix_dynamic_asset(asset, t, touched_dyn)
                if applied:
                    changed.add(file)
                    for o in touched_dyn:
                        changed.add(file_of(o))
                    report.atlases.append(f"{asset.name} [{file}]: dynamiczny - naprawiono ({', '.join(applied)})")
            elif tex_issue:
                report.problems.append(f"{asset.name} [{file}]: atlas dynamiczny może nie móc dopisywać "
                                       f"glifów w runtime ({tex_issue})")
            if not missing:
                continue
            if ttf is None:
                report.problems.append(f"{asset.name} [{file}]: atlas dynamiczny bez osadzonego fontu źródłowego")
            elif getattr(ttf, "fontpl_fixed", False):
                report.atlases.append(f"{asset.name} [{file}]: dynamiczny - litery z naprawionego fontu źródłowego")
            else:
                report.atlases.append(f"{asset.name} [{file}]: dynamiczny - font źródłowy ma komplet liter")
            continue
        if not missing:
            continue
        how = "z fontu źródłowego"
        if ttf is None and library:
            candidate = library.get(_norm(asset.name))
            if candidate is not None and font_matches_atlas(candidate, t):
                ttf, how = candidate, "z fontu gry o tej samej nazwie (metryki zgodne z atlasem)"
            elif candidate is not None:
                report.problems.append(f"{asset.name} [{file}]: font gry o tej nazwie ma inne metryki "
                                       "niż atlas (inna wersja kroju) - składam w atlasie")
        try:
            result = unity_tmp.patch_asset(
                env, asset, ttf, chars,
                drawn_accents=font_options.drawn_accents if font_options else False,
                mirror_grave=font_options.mirror_grave if font_options else True,
            )
        except ValueError as exc:
            report.problems.append(f"{asset.name} [{file}]: {exc}")
            continue
        rep = result.report
        if ttf is None:
            how = "złożone w atlasie (baza z atlasu + znak FontPL)"
        report.atlases.append(f"{asset.name} [{file}]: wstawiono {''.join(rep.added)} {how}"
                              + (f", kerning +{rep.kerning_pairs}" if rep.kerning_pairs else "")
                              + (f", atlas {rep.grown_to[0]}x{rep.grown_to[1]}" if rep.grown_to else ""))
        for char, why in rep.skipped:
            report.problems.append(f"{asset.name} [{file}]: {char} pominięte - {why}")
        changed.add(file)
        for obj in result.touched_objects:
            changed.add(file_of(obj))
    return changed


def fix_game(target: Path, out_dir: Path, chars: str = ALL, bundles: bool = True, twin_dirs=(),
             previews: bool = True, only=(), skip=(), fix_dynamic: bool = False,
             font_options=None, log=print) -> tuple[Scan, FixReport]:
    """Naprawia fonty gry Unity; wynik w ``out_dir`` (ścieżki względem katalogu gry)."""
    UnityPy = _unitypy()
    data_dir = find_data_dir(Path(target))
    game_root = data_dir.parent
    out_dir = Path(out_dir)
    if out_dir.resolve().is_relative_to(game_root.resolve()):
        raise ValueError("katalog wyjściowy nie może leżeć w katalogu gry")
    before = scan(data_dir, chars, bundles, log)
    report = FixReport()
    allow_fvar = font_options is not None and font_options.instance is not None
    todo = {f.file for f in before.fonts
            if f.missing and (not f.note or (allow_fvar and "fvar" in f.note)) and _wanted(f.name, only, skip)}
    todo |= {t.file for t in before.tmp
             if t.readable and (t.missing or (fix_dynamic and t.texture_issue)) and _wanted(t.name, only, skip)}
    todo_main = {f for f in todo if "/" not in f}
    if any(not t.readable for t in before.tmp):
        report.problems += before.notes
    library = _font_library(data_dir, before)
    generator = generator_for(data_dir, before.unity_version)
    report.readers = (generator, tmp_donor_nodes(data_dir) if generator is None and bundles else None)
    if todo_main:
        mains = main_files(data_dir)
        env = UnityPy.load(*map(str, mains))
        env.typetree_generator, env.fontpl_tmp_nodes = report.readers
        by_name = {p.name.casefold(): p for p in mains}

        def file_of(obj):
            return _container_of(obj, by_name, data_dir)

        changed = _fix_env(env, file_of, todo_main, chars, twin_dirs, report, only, skip, library,
                           fix_dynamic=fix_dynamic, font_options=font_options)
        for path in (data_dir / rel for rel in sorted(changed)):
            target_path = out_dir / path.relative_to(game_root)
            target_path.parent.mkdir(parents=True, exist_ok=True)
            target_path.write_bytes(_save(_env_file_for(env, path), path))
            report.files.append(path.relative_to(game_root).as_posix())
        del env
        gc.collect()
    changed_bundles = []
    for rel in sorted(todo - todo_main):
        path = data_dir / rel
        env = UnityPy.load(str(path))
        env.typetree_generator = generator
        if _fix_env(env, lambda _o, rel=rel: rel, {rel}, chars, twin_dirs, report, only, skip, library,
                    fix_dynamic=fix_dynamic, font_options=font_options):
            target_path = out_dir / path.relative_to(game_root)
            target_path.parent.mkdir(parents=True, exist_ok=True)
            target_path.write_bytes(_save(env.file, path))
            report.files.append(path.relative_to(game_root).as_posix())
            changed_bundles.append((path, target_path))
        del env
        gc.collect()
    if changed_bundles:
        _update_catalogs(data_dir, game_root, out_dir, changed_bundles, report)
    if previews and report.files:
        _previews(game_root, out_dir, report, chars)
    return before, report


def _font_library(data_dir: Path, scan_: Scan) -> dict:
    """Fonty gry z kompletem liter, wg znormalizowanej nazwy - do atlasów bez fontu źródłowego."""
    from fontTools.ttLib import TTFont
    UnityPy = _unitypy()
    wanted = {f.file for f in scan_.fonts if not f.missing and not f.note}
    library: dict = {}
    mains = [data_dir / f for f in wanted if "/" not in f]
    groups = ([mains] if mains else []) + [[data_dir / f] for f in wanted if "/" in f]
    for paths in groups:
        env = UnityPy.load(*map(str, paths))
        for obj in env.objects:
            if obj.type.name == "Font":
                font = obj.read()
                raw = bytes(font.m_FontData or b"")
                if raw and _norm(font.m_Name) not in library:
                    try:
                        ttf = TTFont(io.BytesIO(raw))
                    except Exception:
                        continue
                    if "fvar" not in ttf:
                        ttf.fontpl_fixed = False
                        library[_norm(font.m_Name)] = ttf
        del env
    gc.collect()
    return library


def _update_catalogs(data_dir: Path, game_root: Path, out_dir: Path, changed, report: FixReport) -> None:
    from . import addressables
    for catalog_path in sorted((data_dir / "StreamingAssets").rglob("catalog.*")):
        if catalog_path.suffix not in (".bin", ".json"):
            continue
        data = catalog_path.read_bytes()
        touched = False
        for old_path, new_path in changed:
            if old_path.name.encode() not in data:
                continue
            data, change = addressables.update_catalog(catalog_path.name, data, old_path.name,
                                                       old_path.read_bytes(), new_path.read_bytes())
            report.catalog.append(f"{catalog_path.name}: {change.bundle} rozmiar {change.old_size} -> "
                                  f"{change.new_size}, CRC {change.old_crc:08x} -> {change.new_crc:08x} "
                                  f"({change.note})")
            touched = True
        if touched:
            target = out_dir / catalog_path.relative_to(game_root)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            report.files.append(catalog_path.relative_to(game_root).as_posix())
    hash_file = data_dir / "StreamingAssets" / "aa" / "catalog.hash"
    if report.catalog and hash_file.exists():
        report.problems.append("catalog.hash pozostawiony bez zmian - lokalny katalog nie jest pobierany, "
                               "ale sprawdź uruchomienie gry")


def _previews(game_root: Path, out_dir: Path, report: FixReport, chars: str) -> None:
    import tempfile

    from PIL import Image

    from . import render, tmp_atlas, unity_tmp
    UnityPy = _unitypy()
    for name, before, after in report.font_pairs:   # osadzone TTF: przed / po
        with tempfile.TemporaryDirectory() as tmp:
            old, new = Path(tmp) / "przed.ttf", Path(tmp) / f"{name}.ttf"
            old.write_bytes(before)
            new.write_bytes(after)
            png = out_dir / "podglad" / f"font-{name}.png"
            render.preview(new, png, before=old)
        report.previews.append(png.relative_to(out_dir).as_posix())
    sample = "Zażółć gęślą jaźń. ĄĆĘŁŃÓŚŹŻ"
    data_dir = find_data_dir(game_root)
    rel_data = data_dir.relative_to(game_root)
    non_cat = [r for r in report.files if not Path(r).name.startswith("catalog.")]
    main_rels = [r for r in non_cat if "/" not in Path(r).relative_to(rel_data).as_posix()]
    bundle_rels = [r for r in non_cat if r not in main_rels]
    envs = []
    if main_rels:
        patched = {Path(r).name.casefold(): out_dir / r for r in main_rels}
        load_paths = [str(patched.get(p.name.casefold(), p)) for p in main_files(data_dir)]
        for name, p in patched.items():
            if not any(Path(lp).name.casefold() == name for lp in load_paths):
                load_paths.append(str(p))
        envs.append((out_dir / main_rels[0], UnityPy.load(*load_paths), {Path(r).name.casefold() for r in main_rels}))
    for rel in bundle_rels:
        p = out_dir / rel
        envs.append((p, UnityPy.load(str(p)), None))
    for path, env, only_names in envs:
        env.typetree_generator, env.fontpl_tmp_nodes = report.readers
        rows = []
        for asset in unity_tmp.font_assets(env):
            if only_names is not None:
                fname = Path(str(getattr(asset.obj.assets_file, "name", ""))).name.casefold()
                if fname not in only_names:
                    continue
            if asset.missing(chars):
                continue
            try:
                atlases = [p[0] for p in unity_tmp.atlas_images(asset)]
            except ValueError:
                continue
            rows.append((asset.name, 255 - tmp_atlas.render_text(asset.tree, atlases, sample, scale=0.6)))
        if rows:
            width = max(r[1].shape[1] for r in rows) + 20
            sheet = Image.new("L", (width, sum(r[1].shape[0] + 24 for r in rows) + 10), 255)
            from PIL import ImageDraw
            draw, y = ImageDraw.Draw(sheet), 5
            for name, img in rows:
                draw.text((10, y), name, fill=120)
                sheet.paste(Image.fromarray(img), (10, y + 16))
                y += img.shape[0] + 24
            png = out_dir / "podglad" / (path.name + ".png")
            png.parent.mkdir(parents=True, exist_ok=True)
            sheet.save(png)
            report.previews.append(png.relative_to(out_dir).as_posix())
        del env


def verify_output(out_dir: Path, report: FixReport, chars: str = ALL, only=(), skip=(),
                  fix_dynamic: bool = False) -> list[str]:
    """Ponowny odczyt zapisanych plików: czego nadal brakuje (puste = wszystko OK)."""
    UnityPy = _unitypy()
    from . import unity_tmp
    problems = []
    for rel in report.files:
        path = out_dir / rel
        if path.name.startswith("catalog."):
            continue
        env = UnityPy.load(str(path))
        env.typetree_generator, env.fontpl_tmp_nodes = report.readers
        for obj in env.objects:
            if obj.type.name == "Font":
                font = obj.read()
                raw = bytes(font.m_FontData or b"")
                missing, note = _font_missing(raw, chars) if raw else ("", "")
                if missing and not note and _wanted(font.m_Name, only, skip):
                    problems.append(f"{rel}: font {font.m_Name} nadal bez {missing}")
        for asset in unity_tmp.font_assets(env):
            if not _wanted(asset.name, only, skip):
                continue
            if asset.tree.get("m_AtlasPopulationMode") == 1:
                if fix_dynamic:
                    tex_issue = _dynamic_texture_issue(asset.obj, asset.tree)
                    if tex_issue:
                        problems.append(f"{rel}: {asset.name} nadal ma problem tekstury dynamicznej ({tex_issue})")
            else:
                missing = asset.missing(chars)
                if missing:
                    problems.append(f"{rel}: {asset.name} nadal bez {missing}")
        del env
    return problems


def render_report(scan_: Scan, report: FixReport, problems_after: list[str]) -> str:
    """Szkic docs/FONT.md - fakty z narzędzia; wygląd w grze trzeba potwierdzić osobno."""
    lines = ["# Fonty — raport FontPL (unity-napraw)", "",
             f"Gra: `{scan_.data_dir}` (Unity {scan_.unity_version or '?'})", "",
             "## Stan przed naprawą", "", "```", render_scan(scan_), "```", ""]
    for title, items in (("Naprawione fonty", report.fonts), ("Uzupełnione atlasy TextMeshPro", report.atlases),
                         ("Katalog Addressables", report.catalog), ("Pliki do paczki", report.files),
                         ("Podglądy do akceptacji", report.previews), ("Problemy / do zrobienia", report.problems)):
        if items:
            lines += [f"## {title}", ""] + [f"- {x}" for x in items] + [""]
    lines += ["## Ponowny odczyt zapisanych plików", ""]
    lines += [f"- {p}" for p in problems_after] if problems_after else ["- wszystkie litery obecne"]
    lines += ["", "Test na kopii nie potwierdza wyglądu ani działania w grze — sprawdź w grze."]
    return "\n".join(lines) + "\n"
