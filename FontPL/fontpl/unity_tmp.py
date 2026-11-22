"""Font assety TextMeshPro w plikach Unity (UnityPy): lista, wstawianie glifów, weryfikacja.

Wymaga ``UnityPy`` (wspólny ``.venv`` toolboxa). Oryginał nigdy nie jest
nadpisywany: plik wczytujemy z jego miejsca (żeby tekstury strumieniowane
z ``.resS`` dało się odczytać), a wynik zapisujemy pod inną ścieżką.
Tekstura atlasu po zmianie trafia do pliku inline (bez ``.resS``).

Obsługiwany jest format TMP 1.4+/3.x/Unity 6 (``m_GlyphTable``,
``m_CharacterTable``, ``m_AtlasTextures``). Stary format (``m_glyphInfoList``,
TMP < 1.4) jest rozpoznawany i zgłaszany jako nieobsługiwany.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from . import tmp_atlas as ta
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

    def missing(self, chars: str = ALL) -> str:
        have = ta.characters(self.tree)
        return "".join(c for c in chars if ord(c) not in have)


def _is_font_asset(tree: dict) -> bool:
    return isinstance(tree, dict) and "m_GlyphTable" in tree and "m_CharacterTable" in tree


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
            if _is_font_asset(tree):
                return obj.serialized_type.nodes
    raise ValueError(f"{typetree_from}: brak font assetu TMP z typetree")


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
            if donor is not None and _class_name(obj) in ("TMP_FontAsset", ""):
                try:
                    tree, used = obj.read_typetree(donor), donor
                except Exception:
                    tree = None
        if tree is None:
            continue
        if "m_glyphInfoList" in tree and not _is_font_asset(tree):
            out.append(FontAsset(tree.get("m_Name", "?") + " [stary format TMP]", obj.path_id, tree, obj, used))
        elif _is_font_asset(tree):
            out.append(FontAsset(tree.get("m_Name", "?"), obj.path_id, tree, obj, used))
    return out


def _class_name(obj) -> str:
    try:
        return obj.parse_monobehaviour_head().m_Script.deref_parse_as_object().m_ClassName
    except Exception:
        return ""


def _local(obj, pptr: dict):
    """Obiekt wskazywany przez PPtr - tylko z tego samego pliku."""
    if pptr.get("m_FileID", 0) != 0:
        raise ValueError(f"atlas w innym pliku (FileID {pptr['m_FileID']}) - otwórz plik, który go zawiera")
    target = obj.assets_file.objects.get(pptr["m_PathID"])
    if target is None:
        raise ValueError(f"brak obiektu PathID {pptr['m_PathID']}")
    return target


def atlas_image(asset: FontAsset) -> tuple[np.ndarray, object]:
    textures = asset.tree.get("m_AtlasTextures") or []
    if len(textures) != 1:
        raise ValueError(f"{asset.name}: atlasów {len(textures)} - obsługiwany jest jeden (bez multi-atlas)")
    tex_obj = _local(asset.obj, textures[0])
    tex = tex_obj.read()
    img = tex.image
    alpha = img.getchannel("A") if img.mode in ("RGBA", "LA") else img.convert("L")
    return np.asarray(alpha, dtype=np.uint8).copy(), tex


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


def patch_asset(env, asset: FontAsset, font, chars: str = ALL, spread: float | None = None,
                replace: bool = False) -> Result:
    """Wstawia brakujące ``chars`` do jednego font assetu w załadowanym środowisku (bez zapisu pliku).

    ``font`` (TTFont) - litery renderowane z fontu; ``None`` - składane w atlasie
    (baza piksel w piksel z atlasu, znak dorysowany przez FontPL).
    """
    if asset.name.endswith("[stary format TMP]"):
        raise ValueError(f"{asset.name}: stary format TMP nie jest obsługiwany")
    todo = chars if replace else asset.missing(chars)
    if not todo:
        return Result(asset.name, ta.PatchReport(), 0)
    t = asset.tree
    atlas, tex = atlas_image(asset)
    face = t["m_FaceInfo"]
    if font is not None:
        tiles = ta.render_tiles(font, todo, float(face["m_PointSize"]), int(t["m_AtlasPadding"]),
                                int(t.get("m_AtlasRenderMode", 4165)), spread=spread)
        sources, why = {}, "font źródłowy nie ma tej litery"
    else:
        tiles, sources = ta.tiles_from_atlas(t, atlas, todo, spread=spread)
        why = "atlas nie ma litery bazowej"
    new_atlas, report = ta.patch(t, atlas, tiles, replace=replace)
    report.sources = sources
    report.skipped += [(c, why) for c in todo if c not in {tl.char for tl in tiles}]
    _save_texture(tex, new_atlas)
    materials = _materials_for(env, t["m_AtlasTextures"][0]["m_PathID"])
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
    return Result(asset.name, report, len(materials))


def save_env_file(env, src: Path) -> bytes:
    """Bajty zmienionego pliku (bundle - kompresja LZ4, jak w buildach gier)."""
    is_bundle = src.read_bytes()[:8].startswith(BUNDLE_SIGNATURES)
    return env.file.save(packer="lz4") if is_bundle else env.file.save()


def patch_file(src: Path, dst: Path, ttf: Path | None, assets: list[str] | None = None, chars: str = ALL,
               spread: float | None = None, typetree_from: Path | None = None,
               replace: bool = False) -> list[Result]:
    """Wstawia brakujące ``chars`` do font assetów TMP w ``src``; zapis do ``dst``."""
    from fontTools.ttLib import TTFont
    if src.resolve() == dst.resolve():
        raise ValueError("zapis musi iść do innego pliku niż oryginał")
    env = _unitypy().load(str(src))
    font = TTFont(str(ttf)) if ttf is not None else None
    results = [patch_asset(env, asset, font, chars, spread, replace)
               for asset in font_assets(env, typetree_from) if not assets or asset.name in assets]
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
        if not missing and not asset.name.endswith("]"):
            atlas, _ = atlas_image(asset)
            if atlas.shape != (asset.tree["m_AtlasHeight"], asset.tree["m_AtlasWidth"]):
                missing = f"atlas {atlas.shape[::-1]} ≠ asset"
        out[asset.name] = missing
    return out
