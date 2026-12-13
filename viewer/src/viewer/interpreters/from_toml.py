"""A model's group mapping, `models/<model>.toml` → Groups."""

import tomllib
from pathlib import Path

from viewer.core.scene import Groups, Layer

LAYER_KEYS = {layer.name.lower(): layer for layer in Layer}
KEYS = {"house", "slab", "hidden", *LAYER_KEYS}


def read(path: Path) -> Groups:
    data = tomllib.loads(path.read_text())
    if unknown := data.keys() - KEYS:
        raise ValueError(f"{path}: unknown keys {sorted(unknown)}")
    pairs = [
        (name, layer) for key, layer in LAYER_KEYS.items() for name in data.get(key, [])
    ]
    layers = dict(pairs)
    if len(layers) < len(pairs):
        raise ValueError(f"{path}: a group is in two layers")
    return Groups(
        house=frozenset(data["house"]),
        slab=frozenset(data.get("slab", [])),
        hidden=frozenset(data.get("hidden", [])),
        layers=layers,
    )
