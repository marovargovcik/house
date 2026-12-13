"""Group summary: what a mapping is written from."""

import numpy as np

from viewer.core.scene import Chunk
from viewer.core.summary import groups

TRIANGLE = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0]], dtype=float)


def test_groups_sum_their_inner_groups() -> None:
    """Two triangles in a/b, one 2 m up in a/c: a holds all three, spans z 0..2
    and lists the glass (2 triangles) before the brick (1)."""
    chunks = [
        Chunk(("SketchUp", "a", "b"), "glass", np.concatenate([TRIANGLE, TRIANGLE])),
        Chunk(("SketchUp", "a", "c"), "brick", TRIANGLE + np.array([0, 0, 2])),
    ]
    a, b, c = groups(chunks)
    assert (a.path, a.triangles, a.materials) == (("a",), 3, ("glass", "brick"))
    assert (a.low, a.high) == ((0, 0, 0), (1, 1, 2))
    assert (b.path, b.triangles, c.path, c.low[2]) == (("a", "b"), 2, ("a", "c"), 2)
