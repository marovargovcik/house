# house

Planning a self-build house on a sloped plot near Trenčín.

- [`terrain/`](./terrain/index.html) — the plot in 3D from the survey, to turn
  around in a browser: [open it](https://marovargovcik.github.io/house/terrain/)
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
