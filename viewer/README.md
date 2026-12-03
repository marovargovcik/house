# viewer

The SketchUp model of the house as one web page: turn layers on and off, cut
the house open at any height, and walk through it.

## Build the page

Export the model from SketchUp as COLLADA (`.dae`, with textures), then run
from `viewer/`:

```bash
uv run build path/to/model.dae web/index.html
```

`web/index.html` is committed; GitHub Pages serves it once Pages is set to
deploy from GitHub Actions. The page loads
three.js from a CDN, so it needs an internet connection.

## What the page shows

- **Layers:** SketchUp tags are lost in the export, so the layers are picked by
  hand from the model's groups. A new export with renamed groups needs the
  lists in `core/scene.py` updated.
- **Colours only:** each texture is replaced by its average colour.
- **Furniture** is simplified to about a quarter of its triangles; small
  details round off at 1 cm.
- **Terrain** is cut out under the house's floor slab.
- The old lower level (garage and storage) is left out.

## On a phone

Drag to orbit, pinch to zoom, double-tap to orbit around a point. Walk mode
shows a joystick to move; drag anywhere else to look around. The panel folds
into a menu button on small screens.
