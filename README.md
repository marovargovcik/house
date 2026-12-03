# house

Tools for planning a self-build house on a sloped plot near Trenčín. The house
is a simple rectangle with the garage dug into the slope.

| Project | What it does |
|---|---|
| [`roof/`](./roof/README.md) | Roof cost and usable attic area for a range of pitches |
| [`terrain/`](./terrain/README.md) | A 3D view of the plot to rotate in a browser |
| [`viewer/`](./viewer/README.md) | The SketchUp model as a web page to walk through |
| [`3d/`](./3d/general-rules.md) | Floor-plan ideas and their variants, in Slovak |

## Setup

```bash
git config core.hooksPath .githooks   # run the checks before each commit
```

Then follow the project's README. In VS Code, open `house.code-workspace`.

## Docs

- [`data/README.md`](./data/README.md) — the survey and the plot's coordinates
- [`CLAUDE.md`](./CLAUDE.md) — coding rules
- [`REVIEW.md`](./REVIEW.md) — code review rules
