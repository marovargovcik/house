"""SketchUp COLLADA export (.dae and its texture folder) → chunks and materials."""

import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from PIL import Image

from viewer.core.scene import Array, Chunk, Material

NS = "{http://www.collada.org/2005/11/COLLADASchema}"
UNTEXTURED = (0.8, 0.8, 0.8)


def _find(el: ET.Element, path: str) -> ET.Element:
    found = el.find(path.replace("c:", NS))
    if found is None:
        raise ValueError(f"<{el.tag}> has no {path}")
    return found


def _text(el: ET.Element, path: str) -> str:
    return _find(el, path).text or ""


def _attr(el: ET.Element, name: str) -> str:
    value = el.get(name)
    if value is None:
        raise ValueError(f"<{el.tag}> has no {name}")
    return value


def _floats(text: str) -> Array:
    return np.array(text.split(), dtype=np.float64)


def _average_colour(image: Path) -> tuple[float, float, float]:
    with Image.open(image) as im:
        pixels = np.asarray(im.convert("RGB").resize((16, 16)), dtype=np.float64)
    r, g, b = (pixels.reshape(-1, 3).mean(0) / 255).tolist()
    return r, g, b


def _materials(root: ET.Element, folder: Path) -> dict[str, Material]:
    images = {_attr(i, "id"): _text(i, "c:init_from") for i in root.iter(f"{NS}image")}
    effects = {}
    for e in root.iter(f"{NS}effect"):
        params = {p.get("sid"): p for p in e.iter(f"{NS}newparam")}
        col = e.find(f".//{NS}diffuse/{NS}color")
        tex = e.find(f".//{NS}diffuse/{NS}texture")
        rgb = UNTEXTURED
        if col is not None:
            r, g, b = _floats(col.text or "")[:3].tolist()
            rgb = r, g, b
        if tex is not None:
            sampler = params[_attr(tex, "texture")]
            surface = params[_text(sampler, ".//c:source")]
            rgb = _average_colour(folder / images[_text(surface, ".//c:init_from")])
        opacity = 1.0
        tr = e.find(f".//{NS}transparent/{NS}color")
        if tr is not None:
            amount = float(_text(e, ".//c:transparency/c:float"))
            opacity = 1 - float(_floats(tr.text or "")[0]) * amount
        effects[_attr(e, "id")] = Material(rgb, opacity)
    return {
        _attr(m, "id"): effects[_attr(_find(m, "c:instance_effect"), "url")[1:]]
        for m in root.iter(f"{NS}material")
    }


def _geometries(root: ET.Element) -> dict[str, list[tuple[str, Array]]]:
    """Each geometry's triangles as (material symbol, vertices (3n, 3))."""
    geoms = {}
    for g in root.iter(f"{NS}geometry"):
        mesh = _find(g, "c:mesh")
        sources = {
            _attr(s, "id"): _floats(_text(s, "c:float_array"))
            for s in mesh.findall(f"{NS}source")
        }
        verts = {}
        for v in mesh.findall(f"{NS}vertices"):
            pos = next(
                i for i in v.findall(f"{NS}input") if i.get("semantic") == "POSITION"
            )
            verts[_attr(v, "id")] = sources[_attr(pos, "source")[1:]].reshape(-1, 3)
        parts = []
        for t in mesh.findall(f"{NS}triangles"):
            inputs = t.findall(f"{NS}input")
            stride = max(int(_attr(i, "offset")) for i in inputs) + 1
            vin = next(i for i in inputs if i.get("semantic") == "VERTEX")
            p = np.array(_text(t, "c:p").split(), dtype=np.int64).reshape(-1, stride)
            corners = p[:, int(_attr(vin, "offset"))]
            parts.append(
                (_attr(t, "material"), verts[_attr(vin, "source")[1:]][corners])
            )
        geoms[_attr(g, "id")] = parts
    return geoms


def read(dae: Path) -> tuple[list[Chunk], dict[str, Material]]:
    root = ET.parse(dae).getroot()
    scale = float(_attr(_find(root, "c:asset/c:unit"), "meter"))
    materials = _materials(root, dae.parent)
    geoms = _geometries(root)
    lib = root.find(f"{NS}library_nodes")
    lib_nodes = {_attr(n, "id"): n for n in lib} if lib is not None else {}
    chunks: list[Chunk] = []

    def walk(node: ET.Element, m: Array, path: tuple[str, ...]) -> None:
        mat_el = node.find(f"{NS}matrix")
        if mat_el is not None:
            m = m @ _floats(mat_el.text or "").reshape(4, 4)
        path = (*path, node.get("name") or "")
        for ig in node.findall(f"{NS}instance_geometry"):
            bind = {
                _attr(im, "symbol"): _attr(im, "target")[1:]
                for im in ig.iter(f"{NS}instance_material")
            }
            for symbol, v in geoms[_attr(ig, "url")[1:]]:
                world = (v @ m[:3, :3].T + m[:3, 3]) * scale
                chunks.append(Chunk(path, bind[symbol], world))
        for child in node.findall(f"{NS}node"):
            walk(child, m, path)
        for inst in node.findall(f"{NS}instance_node"):
            walk(lib_nodes[_attr(inst, "url")[1:]], m, path)

    walk(_find(root, "c:library_visual_scenes/c:visual_scene/c:node"), np.eye(4), ())
    return chunks, materials
