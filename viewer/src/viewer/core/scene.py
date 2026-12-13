"""Model parts → one mesh per layer and material, ready to encode."""

from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum

import numpy as np
import numpy.typing as npt

from viewer.core import geometry

Array = npt.NDArray[np.float64]

FURNITURE_GRID = 0.01  # m; vertex-clustering cell for furniture decimation
WELD_GRID = 1e-4  # m; merges only vertices that are the same point

# A house group with more triangles than this is furniture, not structure.
STRUCTURE_LIMIT = 500


class Layer(StrEnum):
    TERRAIN = "Terrain"
    ROOF = "Roof"
    CEILING = "Ceiling"
    STRUCTURE = "Walls & floors"
    WINDOWS = "Windows"
    FURNITURE = "Furniture"


@dataclass(frozen=True, slots=True)
class Groups:
    """Where the model's groups go, by node name: a top-level group or one
    directly inside it, the inner one winning. Written per model, since the
    export loses SketchUp's tags."""

    house: frozenset[str]  # top-level groups of the house; the rest is terrain
    slab: frozenset[str]  # the floor slab; the terrain under it is cut away
    hidden: frozenset[str]  # left out of the page
    layers: Mapping[str, Layer]  # the rest of the house goes by size


@dataclass(frozen=True, slots=True)
class Material:
    rgb: tuple[float, float, float]
    opacity: float


@dataclass(frozen=True, slots=True)
class Chunk:
    """Triangles of one material, as world vertices (3n, 3) in metres, Z up."""

    path: tuple[str, ...]  # node names from the root: ("SketchUp", top, second, …)
    material: str
    vertices: Array


@dataclass(frozen=True, slots=True)
class Mesh:
    """Indexed triangles, Y up as glTF wants."""

    layer: Layer
    material: Material
    positions: Array
    indices: npt.NDArray[np.int64]


def named(path: tuple[str, ...]) -> tuple[str, ...]:
    """The names a group mapping can match, inner first."""
    return path[2:3] + path[1:2]


def unit(path: tuple[str, ...]) -> str:
    """The group a chunk is sized by: the one directly inside a top-level group."""
    return path[min(len(path), 3) - 1]


def missing(groups: Groups, chunks: Sequence[Chunk]) -> list[str]:
    """Names in the mapping that match no group in the model."""
    found = {name for c in chunks for name in named(c.path)}
    mapped = groups.house | groups.slab | groups.hidden | groups.layers.keys()
    return sorted(mapped - found)


def layer_of(path: tuple[str, ...], sizes: Mapping[str, int], groups: Groups) -> Layer:
    for name in named(path):
        if name in groups.layers:
            return groups.layers[name]
    if len(path) < 2 or path[1] not in groups.house:
        return Layer.TERRAIN
    part = unit(path)
    if sizes[part] < STRUCTURE_LIMIT and not part.startswith("instance"):
        return Layer.STRUCTURE
    return Layer.FURNITURE


def slab_footprint(chunks: Sequence[Chunk], slab: frozenset[str]) -> Array:
    """XY triangles (n, 3, 2) of the floor slab's underside: its downward faces."""
    found = [c.vertices for c in chunks if slab & set(named(c.path))]
    if not found:
        return np.empty((0, 3, 2))
    return geometry.downward(np.concatenate(found).reshape(-1, 3, 3))[:, :, :2]


def meshes(
    chunks: Sequence[Chunk], materials: Mapping[str, Material], groups: Groups
) -> list[Mesh]:
    kept = [c for c in chunks if not groups.hidden & set(named(c.path))]
    sizes = Counter[str]()
    for c in kept:
        sizes[unit(c.path)] += len(c.vertices) // 3
    hole = slab_footprint(kept, groups.slab)
    grouped: defaultdict[tuple[Layer, str], list[Array]] = defaultdict(list)
    for c in kept:
        layer = layer_of(c.path, sizes, groups)
        cut = layer is Layer.TERRAIN and len(hole) > 0
        v = geometry.cut_out(c.vertices, hole) if cut else c.vertices
        grouped[layer, c.material].append(v)

    out = []
    for (layer, material), vs in grouped.items():
        grid = FURNITURE_GRID if layer is Layer.FURNITURE else WELD_GRID
        pos, tri = geometry.indexed(np.concatenate(vs), grid)
        if len(tri):
            y_up = pos[:, [0, 2, 1]] * np.array([1.0, 1.0, -1.0])
            out.append(Mesh(layer, materials[material], y_up, tri))
    return out
