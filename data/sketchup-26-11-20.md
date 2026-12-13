# SketchUp model 26-11-20

The architect's first model, `26-11-20 Vargovcik RD`, as read from its COLLADA
export. The model itself is too big for the repo; its page is a release asset.

## Model frame

Model coordinates from plot coordinates (see [`README.md`](./README.md)):

```text
x_m = cos 23.5° · x − sin 23.5° · y − 12.30
y_m = sin 23.5° · x + cos 23.5° · y − 40.58
z_m = z − 272.18          # ±0.000 is 272.18 m above sea level, point 2's height
```

Check: point 1 → (6.03, −21.22), point 3 → (26.07, −19.26). The house's walls
run along the model's axes, so 23.5° is also how the house turns on the plot.

## Ground

- Flat triangles between the survey points, 136 of the 140 matching to 1 mm.
- Cut at points 1, 10, 2, 27, 89, 90, 91, 104, 129, 143, 146, 140, 139, 137,
  116, 49, 38, 37, 36, 3; points 141, 142, 144 and 145 lie outside.
- A solid block down to 258.27 m (−13.91), grass on top, soil on the sides.
- Changed from the survey:
  - point 109: 269.69 → 269.39 m
  - point 150: 267.52 → 267.79 m
  - six added points, in plot coordinates and metres above sea level:
    (7.67, 48.71, 267.75), (7.97, 48.30, 267.96), (9.99, 51.23, 267.96),
    (10.99, 52.66, 268.11), (11.11, 52.14, 268.25), (14.80, 57.64, 267.76)
- A gravel strip, about 5 × 20 m, by the road: corners (6.65, 54.55),
  (11.64, 52.38), (23.86, 68.28), (19.03, 70.99), from 267.87 to 269.56 m.

## House

- An L-shaped floor slab, in model coordinates: (10.81, 1.04), (20.81, 1.04),
  (20.81, 27.40), (2.81, 27.40), (2.81, 22.00), (10.81, 22.00). In plot
  coordinates: (37.79, 28.96), (46.96, 24.97), (57.47, 49.13), (40.96, 56.31),
  (38.81, 51.36), (46.15, 48.17).
- Slab underside +0.42, top +0.62 (272.80 m); the model's highest point +6.39.
- An older lower level (garage and storage) under the slab, left out of the
  page.
