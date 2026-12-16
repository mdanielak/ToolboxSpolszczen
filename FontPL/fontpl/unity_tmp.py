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

from . import bitmap_checks, pixel_art
from . import tmp_atlas as ta
from .polish import ALL
from .tmp_format import is_font_asset, is_old_format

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
        return is_old_format(self.tree)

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
            if ta.atlas_render_mode(asset.tree) not in ta.SDF_MODES:
                images = [page[0] for page in atlas_images(asset, rgba=True)]
                sample = pixel_art.line(asset.tree, images, text)
                size = tuple(max(1, round(d * scale)) for d in sample.size)
                rows.append((asset.name, np.asarray(sample.resize(size, Image.Resampling.NEAREST))))
                continue
            atlases = [page[0] for page in atlas_images(asset)]
        except ValueError:
            if skip_unreadable:
                continue
            raise
        rows.append((asset.name, 255 - ta.render_text(asset.tree, atlases, text, scale=scale)))
    if not rows:
        return None
    width = max(img.shape[1] for _, img in rows) + 20
    mode = "RGB" if any(img.ndim == 3 for _, img in rows) else "L"
    sheet = Image.new(mode, (width, sum(img.shape[0] + 24 for _, img in rows) + 10), "white")
    draw, y = ImageDraw.Draw(sheet), 5
    for name, img in rows:
        draw.text((10, y), name, fill="gray")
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


def atlas_images(asset: FontAsset, *, rgba: bool = False) -> list[tuple[np.ndarray, object, object, dict]]:
    """Lista ``(alfa lub RGBA uint8, tex, tex_obj, pptr)`` dla wszystkich stron atlasu."""
    out = []
    for pptr in _atlas_tex_pptrs(asset):
        tex_obj = _resolve(asset.obj, pptr)
        tex = tex_obj.read()
        img = tex.image
        if rgba:
            if img.mode in ("RGBA", "LA"):
                pixels = np.asarray(img if img.mode == "RGBA" else img.convert("RGBA"))
            else:
                pixels = np.full((img.height, img.width, 4), 255, dtype=np.uint8)
                pixels[..., 3] = img.convert("L")
        else:
            alpha = img.getchannel("A") if img.mode in ("RGBA", "LA") else img.convert("L")
            pixels = np.asarray(alpha, dtype=np.uint8).copy()
        out.append((pixels, tex, tex_obj, pptr))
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
    if atlas.ndim == 2:
        rgba = Image.new("RGBA", atlas.shape[::-1], "white")
        rgba.putalpha(Image.fromarray(atlas))
    else:
        rgba = Image.fromarray(atlas)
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
    check: tuple = field(default=(), repr=False)
    path_id: int | None = None


def patch_asset(env, asset: FontAsset, font, chars: str = ALL, spread: float | None = None,
                replace: bool = False, options=None) -> Result:
    """Wstawia brakujące ``chars`` do jednego font assetu w załadowanym środowisku (bez zapisu pliku).

    ``font`` (TTFont) - litery renderowane z fontu; ``None`` - składane w atlasie
    (baza piksel w piksel z atlasu, znak dorysowany przez FontPL). Obsługuje też multi-atlas
    (dopisuje na ostatniej stronie) i zewnętrzne tekstury (``m_FileID != 0``).
    ``options`` (fix.Options) - flagi składania liter w atlasie.
    """
    todo = chars if replace else asset.missing(chars)
    if not todo:
        return Result(asset.name, ta.PatchReport(), 0, path_id=asset.path_id)
    t = asset.tree
    render_mode = ta.atlas_render_mode(t)
    bitmap = render_mode not in ta.SDF_MODES
    pages = atlas_images(asset, rgba=bitmap)
    target_idx = len(pages) - 1
    target_atlas, target_tex, target_tex_obj, tex_pptr = pages[target_idx]
    images = [page[0] for page in pages]
    masks = [image[..., 3] for image in images] if bitmap else images
    target_atlas = masks[-1]
    atlas_arg = masks if len(masks) > 1 else target_atlas
    _, _, pad, point_size, _, _ = ta.atlas_info(t)
    colors = {}
    variant = (getattr(options, "pixel_profiles", None) or {}).get(
        asset.name, getattr(options, "pixel_art", "auto"))
    if bitmap and variant == "auto" and font is None:
        glyphs = ta.tmp_format.glyphs(t, len(pages[0][0]))
        heights = [glyphs[gid]["m_GlyphRect"]["m_Height"] for code, gid in ta.characters(t).items()
                   if code in (65, 69, 97, 101) and gid in glyphs]
        if heights and 0 < max(heights) <= 24 and not getattr(options, "drawn_accents", False):
            variant = "B"
    if bitmap and variant in ("A", "B", "C"):
        tiles, colors = pixel_art.tiles(t, images, todo, variant,
                                        adaptive_marks=getattr(options, "adaptive_marks", False))
        sources = {tile.char: f"pixel-art {variant}" for tile in tiles}
        why = "atlas nie ma litery bazowej"
    elif font is not None:
        tiles = ta.render_tiles(font, todo, point_size, pad, render_mode, spread=spread)
        sources, why = {}, "font źródłowy nie ma tej litery"
    else:
        tiles, sources = ta.tiles_from_atlas(t, atlas_arg, todo, spread=spread, replace=replace,
                                             options=options)
        why = "atlas nie ma litery bazowej"
    new_atlas, report = ta.patch(t, target_atlas, tiles, replace=replace, atlas_index=target_idx)
    report.sources = sources
    report.skipped += [(c, why) for c in todo if c not in {tl.char for tl in tiles}]
    texture = pixel_art.rgba_atlas(t, images[-1], new_atlas, colors, report.added) if bitmap else new_atlas
    _save_texture(target_tex, texture)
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
    check = (target_idx, bitmap_checks.digest(texture)) if bitmap else ()
    return Result(asset.name, report, len(materials), touched_objects=touched, check=check, path_id=asset.path_id)


def save_env_file(env, src: Path) -> bytes:
    """Bajty zmienionego pliku (bundle - kompresja LZ4, jak w buildach gier)."""
    with src.open("rb") as stream:  # tylko nagłówek, nie cały (wielogigabajtowy) bundle
        is_bundle = stream.read(8).startswith(BUNDLE_SIGNATURES)
    return env.file.save(packer="lz4") if is_bundle else env.file.save()


def patch_file(src: Path, dst: Path, ttf: Path | None, assets: list[str] | None = None, chars: str = ALL,
               spread: float | None = None, typetree_from: Path | None = None,
               replace: bool = False, options=None) -> list[Result]:
    """Wstawia brakujące ``chars`` do font assetów TMP w ``src``; zapis do ``dst``."""
    from fontTools.ttLib import TTFont
    if src.resolve() == dst.resolve():
        raise ValueError("zapis musi iść do innego pliku niż oryginał")
    env = _unitypy().load(str(src))
    font = TTFont(str(ttf)) if ttf is not None else None
    try:
        results = [patch_asset(env, asset, font, chars, spread, replace, options=options)
                   for asset in font_assets(env, typetree_from) if not assets or asset.name in assets]
    finally:
        if font is not None:
            font.close()
    if not results:
        raise ValueError("nie znaleziono pasujących font assetów TMP")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(save_env_file(env, src))
    return results


def check_asset(asset, chars, check=(), warnings=None):
    if missing := asset.missing(chars):
        return missing
    try:
        with_color = bool(check and warnings is not None)
        images = [page[0] for page in atlas_images(asset, rgba=with_color)]
        masks = [image[..., 3] for image in images] if with_color else images
        problem = bitmap_checks.validate(asset.tree, masks, chars)
        if problem:
            return problem
        if with_color:
            index, expected = check
            if index >= len(images):
                return "brak zapisanej strony atlasu"
            if bitmap_checks.digest(images[index]) != expected:
                warnings.append(f"{asset.name}: zmiana RGBA po zapisie, sprawdź kompresję i obrysy")
            warnings.extend(f"{asset.name}: {w}" for w in bitmap_checks.warnings_for(asset.tree, images))
    except (ValueError, KeyError, TypeError, IndexError, OverflowError) as exc:
        return f"błąd atlasu: {exc}"
    return ""


def verify(path: Path, chars: str = ALL, typetree_from: Path | None = None,
           results=(), warnings=None) -> dict[str, str]:
    """Ponowny odczyt zapisanego pliku: brakujące znaki w każdym font assecie."""
    env = _unitypy().load(str(path))
    checks = {(r.asset, r.path_id): r.check for r in results}
    out = {}
    for asset in font_assets(env, typetree_from):
        check = checks.pop((asset.name, asset.path_id), ())
        problem = check_asset(asset, chars, check, warnings)
        out[asset.name] = out.get(asset.name) or problem
    for name, pid in checks:
        out[name] = f"brak assetu {pid} po zapisie"
    return out
