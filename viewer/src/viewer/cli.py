"""Entry point: SketchUp COLLADA export → one self-contained 3D page."""

import argparse
from collections import Counter
from pathlib import Path

from viewer.core import glb, scene
from viewer.interpreters import from_collada, to_html


def main() -> None:
    parser = argparse.ArgumentParser(
        description="The SketchUp model as a 3D page to walk through."
    )
    parser.add_argument("dae", type=Path, help="the COLLADA export, model.dae")
    parser.add_argument("html", type=Path, help="write the page here")
    args = parser.parse_args()

    chunks, materials = from_collada.read(args.dae)
    meshes = scene.meshes(chunks, materials)
    data = glb.encode(meshes)
    counts = Counter[scene.Layer]()
    for m in meshes:
        counts[m.layer] += len(m.indices)
    for layer in scene.Layer:
        print(f"{layer.value:16} {counts[layer]:>9} tris")
    print(f"GLB {len(data) / 1e6:.1f} MB")
    to_html.write_html(data, args.html)
    print(f"wrote {args.html}")
