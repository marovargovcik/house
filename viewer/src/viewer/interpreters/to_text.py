"""Group summary → a plain table for writing the group mapping."""

from collections.abc import Sequence

from viewer.core.summary import Group

MATERIALS_SHOWN = 4


def render_groups(groups: Sequence[Group]) -> str:
    lines = ["group  triangles  x  y  z (m, z up, min..max)  materials (most first)"]
    for g in groups:
        name = g.path[0] if len(g.path) == 1 else f"  {g.path[1]}"
        span = "  ".join(f"{lo:.2f}..{hi:.2f}" for lo, hi in zip(g.low, g.high))
        materials = ", ".join(g.materials[:MATERIALS_SHOWN])
        more = len(g.materials) - MATERIALS_SHOWN
        if more > 0:
            materials += f" +{more}"
        lines.append(f"{name}  {g.triangles}  {span}  {materials}")
    return "\n".join(lines)
