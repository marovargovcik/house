"""Meshes → a binary glTF (GLB) file, one node per mesh tagged with its layer."""

import json
import struct
from collections.abc import Sequence
from typing import Any

import numpy as np

from viewer.core.scene import Mesh

ARRAY_BUFFER = 34962
ELEMENT_ARRAY_BUFFER = 34963
FLOAT = 5126
UNSIGNED_INT = 5125


def _padded(data: bytes, fill: bytes) -> bytes:
    return data + fill * (-len(data) % 4)


def encode(meshes: Sequence[Mesh]) -> bytes:
    blobs: list[bytes] = []
    offset = 0
    views: list[dict[str, Any]] = []
    accessors: list[dict[str, Any]] = []
    materials: list[dict[str, Any]] = []
    material_ids: dict[tuple[tuple[float, ...], float], int] = {}

    def view(data: bytes, target: int) -> int:
        nonlocal offset
        views.append(
            {
                "buffer": 0,
                "byteOffset": offset,
                "byteLength": len(data),
                "target": target,
            }
        )
        blob = _padded(data, b"\0")
        blobs.append(blob)
        offset += len(blob)
        return len(views) - 1

    gl_meshes = []
    for m in meshes:
        key = (
            tuple(round(c, 3) for c in m.material.rgb),
            round(m.material.opacity, 2),
        )
        if key not in material_ids:
            material: dict[str, Any] = {
                "pbrMetallicRoughness": {
                    "baseColorFactor": [*key[0], key[1]],
                    "metallicFactor": 0,
                },
                "doubleSided": True,
            }
            if key[1] < 1:
                material["alphaMode"] = "BLEND"
            material_ids[key] = len(materials)
            materials.append(material)
        p = m.positions.astype(np.float32)
        accessors.append(
            {
                "bufferView": view(p.tobytes(), ARRAY_BUFFER),
                "componentType": FLOAT,
                "count": len(p),
                "type": "VEC3",
                "min": p.min(0).tolist(),
                "max": p.max(0).tolist(),
            }
        )
        accessors.append(
            {
                "bufferView": view(
                    m.indices.astype(np.uint32).tobytes(), ELEMENT_ARRAY_BUFFER
                ),
                "componentType": UNSIGNED_INT,
                "count": m.indices.size,
                "type": "SCALAR",
            }
        )
        gl_meshes.append(
            {
                "primitives": [
                    {
                        "attributes": {"POSITION": len(accessors) - 2},
                        "indices": len(accessors) - 1,
                        "material": material_ids[key],
                    }
                ]
            }
        )

    nodes = [
        {"mesh": i, "name": m.layer.value, "extras": {"layer": m.layer.value}}
        for i, m in enumerate(meshes)
    ]
    doc = {
        "asset": {"version": "2.0"},
        "scene": 0,
        "scenes": [{"nodes": list(range(len(nodes)))}],
        "nodes": nodes,
        "meshes": gl_meshes,
        "materials": materials,
        "accessors": accessors,
        "bufferViews": views,
        "buffers": [{"byteLength": offset}],
    }
    js = _padded(json.dumps(doc).encode(), b" ")
    bin_ = b"".join(blobs)
    body = (
        struct.pack("<I4s", len(js), b"JSON")
        + js
        + struct.pack("<I4s", len(bin_), b"BIN\0")
        + bin_
    )
    return struct.pack("<4sII", b"glTF", 2, 12 + len(body)) + body
