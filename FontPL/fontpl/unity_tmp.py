"""Font assety TextMeshPro w plikach Unity (UnityPy): lista, wstawianie glifów, weryfikacja.

Wymaga ``UnityPy`` (wspólny ``.venv`` toolboxa). Oryginał nigdy nie jest
nadpisywany: plik wczytujemy z jego miejsca (żeby tekstury strumieniowane
z ``.resS`` dało się odczytać), a wynik zapisujemy pod inną ścieżką.
Tekstura atlasu po zmianie trafia do pliku inline (bez ``.resS``).

Obsługiwany jest zarówno nowy format TMP (1.4+/3.x/Unity 6: ``m_GlyphTable``,
``m_CharacterTable``, ``m_AtlasTextures``), jak i stary format TMP (< 1.4:
``m_glyphInfoList``, ``m_fontInfo``, ``atlas``/``material``).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from . import tmp_atlas as ta
from .tmp_format import is_font_asset
from .polish import ALL

BUNDLE_SIGNATURES = (b"UnityFS", b"UnityWeb", b"UnityRaw")


def _unitypy():
    try:
        import UnityPy
    except ImportError as exc:  # pragma: no cover - zależy od środowiska
        raise SystemExit("brak UnityPy - użyj wspólnego .venv toolboxa (requirements-tools.txt)") from exc
    return UnityPy


@dataclass
class FontAsset:
    name: str
    path_id: int
    tree: dict = field(repr=False)
    obj: object = field(repr=False)
    nodes: object = field(default=None, repr=False)

    @property
    def mode(self) -> str:
        return "dynamiczny" if self.tree.get("m_AtlasPopulationMode") == 1 else "statyczny"

    @property
    def old_format(self) -> bool:
        return ta.is_old_format(self.tree)

    def missing(self, chars: str = ALL) -> str:
        have = ta.characters(self.tree)
        return "".join(c for c in chars if ord(c) not in have)


def _borrowed_nodes(typetree_from: Path | None):
    """Typetree font assetu TMP z innego pliku (np. bundla), gdy ten go nie ma."""
    if typetree_from is None:
        return None
    env = _unitypy().load(str(typetree_from))
    for obj in env.objects:
        if obj.type.name == "MonoBehaviour":
            try:
                tree = obj.read_typetree()
            except Exception:
                continue
            if is_font_asset(tree):
                return obj.serialized_type.nodes
    raise ValueError(f"{typetree_from}: brak font assetu TMP z typetree")


def load_env(*paths: str | Path):
    """Środowisko UnityPy z podanych plików (oryginały tylko czytane)."""
    return _unitypy().load(*[str(p) for p in paths])


def preview_sheet(assets, text: str, scale: float = 1.0, skip_unreadable: bool = False):
    """Arkusz PIL: nazwa font assetu i tekst złożony z jego atlasu, wiersz pod wierszem; ``None`` bez wierszy.

    ``skip_unreadable`` pomija assety, których atlasu nie da się odczytać (np. w innym pliku).
    """
    from PIL import Image, ImageDraw

    rows = []
    for asset in assets:
        try:
            atlases = [page[0] for page in atlas_images(asset)]
        except ValueError:
            if skip_unreadable:
                continue
            raise
        rows.append((asset.name, 255 - ta.render_text(asset.tree, atlases, text, scale=scale)))
    if not rows:
        return None
    width = max(img.shape[1] for _, img in rows) + 20
    sheet = Image.new("L", (width, sum(img.shape[0] + 24 for _, img in rows) + 10), 255)
    draw, y = ImageDraw.Draw(sheet), 5
    for name, img in rows:
        draw.text((10, y), name, fill=120)
        sheet.paste(Image.fromarray(img), (10, y + 16))
        y += img.shape[0] + 24
    return sheet


def font_assets(env, typetree_from: Path | None = None) -> list[FontAsset]:
    nodes = _borrowed_nodes(typetree_from)
    out = []
    for obj in env.objects:
        if obj.type.name != "MonoBehaviour":
            continue
        tree, used = None, None
        try:
            tree = obj.read_typetree()
        except Exception:
            # typetree pożyczony z innego pliku tej samej gry (--typetree-z albo bundle z TMP);
            # read_typetree sprawdza zgodność długości danych, więc inna wersja TMP nie przejdzie
            donor = nodes if nodes is not None else getattr(env, "fontpl_tmp_nodes", None)
            if donor is not None and _class_name(obj) in ("TMP_FontAsset", "TextMeshProFont", ""):
                try:
                    tree, used = obj.read_typetree(donor), donor
                except Exception:
                    tree = None
        if tree is None:
            continue
        if is_font_asset(tree):
            out.append(FontAsset(tree.get("m_Name", "?"), obj.path_id, tree, obj, used))
    return out


def _class_name(obj) -> str:
    try:
        return obj.parse_monobehaviour_head().m_Script.deref_parse_as_object().m_ClassName
    except Exception:
        return ""


def _resolve(obj, pptr: dict):
    """Obiekt wskazywany przez PPtr (ten sam albo inny załadowany plik ze środowiska)."""
    file_id = pptr.get("m_FileID", 0)
    if file_id != 0:
        externals = getattr(obj.assets_file, "externals", None) or []
        env = getattr(obj.assets_file, "environment", None)
        if 1 <= file_id <= len(externals) and env is not None:
            ext = externals[file_id - 1]
            ext_name = Path(str(getattr(ext, "path", "") or getattr(ext, "name", ""))).name.casefold()
            stack = list((getattr(env, "files", None) or {}).values())
            while stack:
                node = stack.pop()
                if Path(str(getattr(node, "name", ""))).name.casefold() == ext_name:
                    target = (getattr(node, "objects", None) or {}).get(pptr["m_PathID"])
                    if target is not None:
                        return target
                sub = getattr(node, "files", None)
                if sub:
                    stack.extend(sub.values())
        raise ValueError(f"atlas w innym pliku (FileID {file_id}) - otwórz plik, który go zawiera")
    target = obj.assets_file.objects.get(pptr["m_PathID"])
    if target is None:
        raise ValueError(f"brak obiektu PathID {pptr['m_PathID']}")
    return target


_local = _resolve


def _atlas_tex_pptrs(asset: FontAsset) -> list[dict]:
    if asset.old_format:
        tex_pptr = asset.tree.get("atlas") or {}
        if tex_pptr.get("m_PathID"):
            return [tex_pptr]
        mat_pptr = asset.tree.get("material") or {}
        if mat_pptr.get("m_PathID"):
            mat = _resolve(asset.obj, mat_pptr).read()
            for key, env_tex in mat.m_SavedProperties.m_TexEnvs:
                if key == "_MainTex" and env_tex.m_Texture.path_id:
                    return [{"m_FileID": env_tex.m_Texture.file_id, "m_PathID": env_tex.m_Texture.path_id}]
        raise ValueError(f"{asset.name}: brak tekstury atlasu w starym formacie TMP")
    textures = [p for p in (asset.tree.get("m_AtlasTextures") or []) if p and p.get("m_PathID")]
    if not textures:
        raise ValueError(f"{asset.name}: brak tekstur w m_AtlasTextures")
    return textures


def atlas_images(asset: FontAsset) -> list[tuple[np.ndarray, object, object, dict]]:
    """Lista ``(alfa_uint8, tex, tex_obj, pptr)`` dla wszystkich stron atlasu."""
    out = []
    for pptr in _atlas_tex_pptrs(asset):
        tex_obj = _resolve(asset.obj, pptr)
        tex = tex_obj.read()
        img = tex.image
        alpha = img.getchannel("A") if img.mode in ("RGBA", "LA") else img.convert("L")
        out.append((np.asarray(alpha, dtype=np.uint8).copy(), tex, tex_obj, pptr))
    return out


def atlas_image(asset: FontAsset) -> tuple[np.ndarray, object]:
    pages = atlas_images(asset)
    if len(pages) != 1:
        raise ValueError(f"{asset.name}: atlasów {len(pages)} - użyj atlas_images() dla multi-atlasu")
    return pages[0][0], pages[0][1]


def _materials_for(env, texture_path_id: int) -> list:
    out = []
    for obj in env.objects:
        if obj.type.name != "Material":
            continue
        mat = obj.read()
        for key, env_tex in mat.m_SavedProperties.m_TexEnvs:
            if key == "_MainTex" and env_tex.m_Texture.path_id == texture_path_id:
                out.append(mat)
                break
    return out


def _save_texture(tex, atlas: np.ndarray) -> None:
    from PIL import Image
    alpha = Image.fromarray(atlas, "L")
    rgba = Image.new("RGBA", alpha.size, (255, 255, 255, 255))
    rgba.putalpha(alpha)
    stream = getattr(tex, "m_StreamData", None)
    if stream is not None:  # dane inline - nie zależymy od .resS obok pliku
        stream.path, stream.offset, stream.size = "", 0, 0
    tex.m_IsReadable = True
    tex.set_image(rgba, target_format=tex.m_TextureFormat)
    tex.save()


@dataclass
class Result:
    asset: str
    report: ta.PatchReport
    materials: int
    touched_objects: list = field(default_factory=list, repr=False)


def patch_asset(env, asset: FontAsset, font, chars: str = ALL, spread: float | None = None,
                replace: bool = False, drawn_accents: bool = False,
                mirror_grave: bool = True) -> Result:
    """Wstawia brakujące ``chars`` do jednego font assetu w załadowanym środowisku (bez zapisu pliku).

    ``font`` (TTFont) - litery renderowane z fontu; ``None`` - składane w atlasie
    (baza piksel w piksel z atlasu, znak dorysowany przez FontPL). Obsługuje też multi-atlas
    (dopisuje na ostatniej stronie) i zewnętrzne tekstury (``m_FileID != 0``).
    """
    todo = chars if replace else asset.missing(chars)
    if not todo:
        return Result(asset.name, ta.PatchReport(), 0)
    t = asset.tree
    pages = atlas_images(asset)
    target_idx = len(pages) - 1
    target_atlas, target_tex, target_tex_obj, tex_pptr = pages[target_idx]
    atlas_arg = [p[0] for p in pages] if len(pages) > 1 else target_atlas
    _, _, pad, point_size, _, _ = ta.atlas_info(t)
    render_mode = ta.atlas_render_mode(t)
    if font is not None:
        tiles = ta.render_tiles(font, todo, point_size, pad, render_mode, spread=spread)
        sources, why = {}, "font źródłowy nie ma tej litery"
    else:
        tiles, sources = ta.tiles_from_atlas(t, atlas_arg, todo, spread=spread,
                                             drawn_accents=drawn_accents, mirror_grave=mirror_grave,
                                             replace=replace)
        why = "atlas nie ma litery bazowej"
    new_atlas, report = ta.patch(t, target_atlas, tiles, replace=replace, atlas_index=target_idx)
    report.sources = sources
    report.skipped += [(c, why) for c in todo if c not in {tl.char for tl in tiles}]
    _save_texture(target_tex, new_atlas)
    materials = _materials_for(env, tex_pptr["m_PathID"])
    if asset.old_format and (mat_pptr := t.get("material") or {}).get("m_PathID") and not mat_pptr.get("m_FileID"):
        seen_ids = {m.object_reader.path_id for m in materials if getattr(m, "object_reader", None) is not None}
        if mat_pptr["m_PathID"] not in seen_ids:
            materials.append(_resolve(asset.obj, mat_pptr).read())
    for mat in materials:
        mat.m_SavedProperties.m_Floats = [
            (k, float(new_atlas.shape[0]) if k == "_TextureHeight" else
             float(new_atlas.shape[1]) if k == "_TextureWidth" else v)
            for k, v in mat.m_SavedProperties.m_Floats]
        mat.save()
    if asset.nodes is not None:
        asset.obj.save_typetree(t, asset.nodes)
    else:
        asset.obj.save_typetree(t)
    touched = [asset.obj, target_tex_obj] + [
        m.object_reader for m in materials if getattr(m, "object_reader", None) is not None
    ]
    return Result(asset.name, report, len(materials), touched_objects=touched)


def save_env_file(env, src: Path) -> bytes:
    """Bajty zmienionego pliku (bundle - kompresja LZ4, jak w buildach gier)."""
    is_bundle = src.read_bytes()[:8].startswith(BUNDLE_SIGNATURES)
    return env.file.save(packer="lz4") if is_bundle else env.file.save()


def patch_file(src: Path, dst: Path, ttf: Path | None, assets: list[str] | None = None, chars: str = ALL,
               spread: float | None = None, typetree_from: Path | None = None,
               replace: bool = False, drawn_accents: bool = False,
               mirror_grave: bool = True) -> list[Result]:
    """Wstawia brakujące ``chars`` do font assetów TMP w ``src``; zapis do ``dst``."""
    from fontTools.ttLib import TTFont
    if src.resolve() == dst.resolve():
        raise ValueError("zapis musi iść do innego pliku niż oryginał")
    env = _unitypy().load(str(src))
    font = TTFont(str(ttf)) if ttf is not None else None
    try:
        results = [patch_asset(env, asset, font, chars, spread, replace,
                               drawn_accents=drawn_accents, mirror_grave=mirror_grave)
                   for asset in font_assets(env, typetree_from) if not assets or asset.name in assets]
    finally:
        if font is not None:
            font.close()
    if not results:
        raise ValueError("nie znaleziono pasujących font assetów TMP")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(save_env_file(env, src))
    return results


def verify(path: Path, chars: str = ALL, typetree_from: Path | None = None) -> dict[str, str]:
    """Ponowny odczyt zapisanego pliku: brakujące znaki w każdym font assecie."""
    env = _unitypy().load(str(path))
    out = {}
    for asset in font_assets(env, typetree_from):
        missing = asset.missing(chars)
        if not missing:
            try:
                pages = atlas_images(asset)
            except ValueError as exc:
                if "atlas w innym pliku" not in str(exc):
                    missing = str(exc)
            else:
                atlas_w, atlas_h, _, _, _, _ = ta.atlas_info(asset.tree)
                if pages[0][0].shape != (atlas_h, atlas_w):
                    missing = f"atlas {pages[0][0].shape[::-1]} ≠ asset {atlas_w}x{atlas_h}"
        out[asset.name] = missing
    return out
