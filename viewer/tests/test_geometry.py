"""Hand-checked terrain cut-out and vertex welding."""

import numpy as np
import pytest

from viewer.core import geometry

# The unit square at z = 0 as two triangles.
SQUARE = np.array(
    [[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 0, 0], [1, 1, 0], [0, 1, 0]], dtype=float
)


def test_cut_out_keeps_only_ground_outside_the_hole() -> None:
    """A 4 m ground square with the middle 2 m cut: area 16 - 4 = 12 m², with
    the 0.2 m split cells lining up with the hole's edge exactly."""
    ground = SQUARE * [4, 4, 1]
    hole = (SQUARE[:, :2] * 2 + 1).reshape(-1, 3, 2)
    t = geometry.cut_out(ground, hole, cell=0.2).reshape(-1, 3, 3)
    area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2
    assert area.sum() == pytest.approx(12.0)
    assert not geometry.inside(t.mean(1)[:, :2], hole).any()


def test_indexed_welds_shared_corners_and_drops_collapsed_triangles() -> None:
    """Two triangles share 2 corners → 4 points. A 2 m grid merges all of the
    half-size square's corners into one cell, so both triangles collapse."""
    pos, tri = geometry.indexed(SQUARE, 1e-4)
    assert (len(pos), len(tri)) == (4, 2)
    assert len(geometry.indexed(SQUARE * 0.5, 2.0)[1]) == 0
