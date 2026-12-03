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

TERRAIN = "group_0"
HOUSE = "group_2"
SLAB = "group_177"
# Second-level groups under the house group, picked by hand from their bounding
# boxes: the export loses SketchUp's tags.
ROOF = frozenset({"group_55", "group_531"})
CEILING = frozenset({"group_231", "group_62"})
WINDOWS = frozenset({"okno_otvarave"})
# The old lower level (garage and storage under the slab), dropped from the design.
LOWER_LEVEL = frozenset({"group_296", "group_323", "group_474"})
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


def _second(chunk: Chunk) -> str | None:
    return chunk.path[2] if len(chunk.path) > 2 else None


def layer_of(path: tuple[str, ...], sizes: Mapping[str, int]) -> Layer:
    if len(path) < 3 or path[1] != HOUSE:
        return Layer.TERRAIN
    second = path[2]
    if second in ROOF:
        return Layer.ROOF
    if second in CEILING:
        return Layer.CEILING
    if second in WINDOWS:
        return Layer.WINDOWS
    if sizes[second] < STRUCTURE_LIMIT and not second.startswith("instance"):
        return Layer.STRUCTURE
    return Layer.FURNITURE


def slab_footprint(chunks: Sequence[Chunk]) -> Array:
    """XY triangles (n, 3, 2) of the floor slab's underside: its downward faces."""
    slab = np.concatenate([c.vertices for c in chunks if _second(c) == SLAB])
    return geometry.downward(slab.reshape(-1, 3, 3))[:, :, :2]


def meshes(chunks: Sequence[Chunk], materials: Mapping[str, Material]) -> list[Mesh]:
    kept = [c for c in chunks if _second(c) not in LOWER_LEVEL]
    sizes = Counter[str]()
    for c in kept:
        if (second := _second(c)) is not None:
            sizes[second] += len(c.vertices) // 3
    hole = slab_footprint(kept)
    grouped: defaultdict[tuple[Layer, str], list[Array]] = defaultdict(list)
    for c in kept:
        v = geometry.cut_out(c.vertices, hole) if c.path[1] == TERRAIN else c.vertices
        grouped[layer_of(c.path, sizes), c.material].append(v)

    out = []
    for (layer, material), vs in grouped.items():
        grid = FURNITURE_GRID if layer is Layer.FURNITURE else WELD_GRID
        pos, tri = geometry.indexed(np.concatenate(vs), grid)
        if len(tri):
            y_up = pos[:, [0, 2, 1]] * np.array([1.0, 1.0, -1.0])
            out.append(Mesh(layer, materials[material], y_up, tri))
    return out
