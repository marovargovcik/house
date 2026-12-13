# viewer

The SketchUp model of the house as one web page: turn layers on and off, cut
the house open at any height, and walk through it.

## Build the page

1. Export the model from SketchUp as COLLADA (`.dae`, with textures).
2. List its groups, from `viewer/`:

   ```bash
   uv run groups path/to/model.dae > groups.txt
   ```

3. Ask Claude to write `models/<model>.toml` from `groups.txt`, which says
   which groups go where (`models/26-11-20.toml` is an example):
   - `house`: the top-level groups of the house; every other group is terrain
   - `slab`: the floor slab; the terrain under it is cut away
   - `hidden`: left out of the page
   - `roof`, `ceiling`, `windows`, `structure`, `furniture`, `terrain`: groups
     put on that layer; the rest of the house goes by size, small groups as
     walls and floors and big ones or components as furniture

   A name is a top-level group or one directly inside it.
4. Build the page:

   ```bash
   uv run build path/to/model.dae models/<model>.toml web/index.html
   ```

`web/index.html` is committed; GitHub Pages serves it once Pages is set to
deploy from GitHub Actions. The page loads
three.js from a CDN, so it needs an internet connection.

## What the page shows

- **Layers:** SketchUp tags are lost in the export, so the layers come from
  the model's group mapping. A new export with renamed groups needs a new one.
- **Colours only:** each texture is replaced by its average colour.
- **Furniture** is simplified to about a quarter of its triangles; small
  details round off at 1 cm.
- **Terrain** is cut out under the house's floor slab.
- The old lower level (garage and storage) is left out.

## On a phone

Drag to orbit, pinch to zoom, double-tap to orbit around a point. Walk mode
shows a joystick to move; drag anywhere else to look around. The panel folds
into a menu button on small screens.
