"""Entry points: SketchUp COLLADA export → a group summary, or one 3D page."""

import argparse
import sys
from collections import Counter
from pathlib import Path

from viewer.core import glb, scene, summary
from viewer.interpreters import from_collada, from_toml, to_html, to_text


def main() -> None:
    parser = argparse.ArgumentParser(
        description="The SketchUp model as a 3D page to walk through."
    )
    parser.add_argument("dae", type=Path, help="the COLLADA export, model.dae")
    parser.add_argument("groups", type=Path, help="its group mapping, models/*.toml")
    parser.add_argument("html", type=Path, help="write the page here")
    args = parser.parse_args()

    chunks, materials = from_collada.read(args.dae)
    groups = from_toml.read(args.groups)
    if missing := scene.missing(groups, chunks):
        sys.exit(f"{args.groups}: not in the model: {', '.join(missing)}")
    meshes = scene.meshes(chunks, materials, groups)
    data = glb.encode(meshes)
    counts = Counter[scene.Layer]()
    for m in meshes:
        counts[m.layer] += len(m.indices)
    for layer in scene.Layer:
        print(f"{layer.value:16} {counts[layer]:>9} tris")
    print(f"GLB {len(data) / 1e6:.1f} MB")
    to_html.write_html(data, args.html)
    print(f"wrote {args.html}")


def groups() -> None:
    parser = argparse.ArgumentParser(
        description="What each group of the model holds, to write its mapping from."
    )
    parser.add_argument("dae", type=Path, help="the COLLADA export, model.dae")
    args = parser.parse_args()

    chunks, _ = from_collada.read(args.dae)
    print(to_text.render_groups(summary.groups(chunks)))
