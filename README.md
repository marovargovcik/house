# house

Planning a self-build house on a sloped plot near Trenčín.

Everything to look at is listed on
[marovargovcik.github.io/house](https://marovargovcik.github.io/house/), from
[`index.html`](./index.html).

- [`terrain/`](./terrain/index.html) — the plot in 3D from the survey, to turn
  around in a browser
- [`b/`](./b/index.html) — our house, B, on the plot in 3D
- [`data/`](./data/README.md) — the survey and the plot's coordinates

## The terrain page

- **Ground:** flat triangles between the surveyed points, cut at the fence and
  the road, the same way the architect's SketchUp model is built.
- **Heights:** as in that model, 0 is 272.18 m above sea level.
- **Fence and trees** are where the surveyor measured them; their heights are
  only symbols.

To open it from this folder, serve the repo, since the page reads
`data/terrain.txt`:

```bash
python3 -m http.server   # then open http://localhost:8000/terrain/
```

## Pages too big for the repo

A page like the SketchUp model goes in a GitHub release named `page-<name>`,
as its `index.html`, and is served at `/<name>/`. Add it to `index.html`.
