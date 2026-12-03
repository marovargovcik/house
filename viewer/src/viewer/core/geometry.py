"""Triangle soup operations: footprint tests, terrain cut-out, welding."""

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]
Indices = npt.NDArray[np.int64]


def downward(tris: Array) -> Array:
    """The triangles (n, 3, 3) whose normal points straight down."""
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    return tris[n[:, 2] / np.linalg.norm(n, axis=1) < -0.99]


def inside(pts: Array, tris: Array) -> npt.NDArray[np.bool_]:
    """Which XY points (m, 2) fall inside any of the XY triangles (n, 3, 2)."""
    a, b, c = (tris[:, i][None] for i in range(3))
    p = pts[:, None]

    def side(u: Array, v: Array) -> Array:
        return (v[..., 0] - u[..., 0]) * (p[..., 1] - u[..., 1]) - (
            v[..., 1] - u[..., 1]
        ) * (p[..., 0] - u[..., 0])

    s1, s2, s3 = side(a, b), side(b, c), side(c, a)
    same = ((s1 >= 0) & (s2 >= 0) & (s3 >= 0)) | ((s1 <= 0) & (s2 <= 0) & (s3 <= 0))
    return np.asarray(same.any(1))


def cut_out(v: Array, hole: Array, cell: float = 0.2) -> Array:
    """Drop the triangles whose centre is inside `hole`. Triangles near it are
    split to `cell` first, so the jagged edge stays within the wall thickness."""
    t = v.reshape(-1, 3, 3)
    flat = hole.reshape(-1, 2)
    lo, hi = flat.min(0) - cell, flat.max(0) + cell
    while True:
        edge = np.linalg.norm(t - np.roll(t, 1, axis=1), axis=2).max(1)
        near = (t[:, :, :2].max(1) >= lo).all(1) & (t[:, :, :2].min(1) <= hi).all(1)
        split = (edge > cell) & near
        if not split.any():
            break
        a, b, c = (t[split][:, i] for i in range(3))
        ab, bc, ca = (a + b) / 2, (b + c) / 2, (c + a) / 2
        t = np.concatenate(
            [
                t[~split],
                np.stack([a, ab, ca], 1),
                np.stack([ab, b, bc], 1),
                np.stack([ca, bc, c], 1),
                np.stack([ab, bc, ca], 1),
            ]
        )
    return t[~inside(t.mean(1)[:, :2], hole)].reshape(-1, 3)


def indexed(v: Array, grid: float) -> tuple[Array, Indices]:
    """Weld vertices (3n, 3) that share a `grid` cell into their mean, and drop
    the triangles that collapse. A coarse grid simplifies the mesh."""
    keys = np.round(v / grid).astype(np.int64)
    uniq, idx = np.unique(keys, axis=0, return_inverse=True)
    idx = idx.reshape(-1)
    pos = np.zeros((len(uniq), 3))
    np.add.at(pos, idx, v)
    pos /= np.bincount(idx)[:, None]
    tri = idx.reshape(-1, 3)
    keep = (
        (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])
    )
    return pos, tri[keep]
