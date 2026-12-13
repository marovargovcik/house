"""What each group of the model holds, for writing its group mapping. Pure."""

from collections import Counter, defaultdict
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from viewer.core.scene import Array, Chunk


@dataclass(frozen=True, slots=True)
class Group:
    """A top-level group, or one directly inside it. Metres, Z up."""

    path: tuple[str, ...]  # (top,) or (top, inner)
    triangles: int
    low: tuple[float, float, float]
    high: tuple[float, float, float]
    materials: tuple[str, ...]  # most triangles first


def _point(a: Array) -> tuple[float, float, float]:
    x, y, z = a.tolist()
    return x, y, z


def groups(chunks: Sequence[Chunk]) -> list[Group]:
    """Every group a mapping can name, each top-level one before its own."""
    members: defaultdict[tuple[str, ...], list[Chunk]] = defaultdict(list)
    for c in chunks:
        for depth in (2, 3):
            if len(c.path) >= depth:
                members[c.path[1:depth]].append(c)
    out = []
    for path in sorted(members):
        cs = members[path]
        v = np.concatenate([c.vertices for c in cs])
        tris = Counter[str]()
        for c in cs:
            tris[c.material] += len(c.vertices) // 3
        out.append(
            Group(
                path,
                tris.total(),
                _point(v.min(0)),
                _point(v.max(0)),
                tuple(m for m, _ in tris.most_common()),
            )
        )
    return out
