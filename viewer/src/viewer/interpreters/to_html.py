"""GLB → one self-contained HTML page with the three.js viewer."""

import base64
import json
from importlib.resources import files
from pathlib import Path

from viewer.core.scene import Layer


def render_html(glb: bytes) -> str:
    template = files("viewer.interpreters").joinpath("template.html").read_text()
    layers = json.dumps([layer.value for layer in Layer])
    return template.replace("__LAYERS__", layers).replace(
        "__GLB__", base64.b64encode(glb).decode()
    )


def write_html(glb: bytes, out: Path) -> None:
    out.write_text(render_html(glb), encoding="utf-8")
