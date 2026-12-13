"""Which layer each model group lands in."""

from viewer.core.scene import Groups, Layer, layer_of

SIZES = {"group_9": 499, "group_8": 500, "instance_3": 10, "group_55": 9999}
GROUPS = Groups(
    house=frozenset({"group_2"}),
    slab=frozenset(),
    hidden=frozenset(),
    layers={"group_55": Layer.ROOF, "group_7": Layer.WINDOWS},
)


def test_layer_of() -> None:
    """Outside the house → terrain; mapped groups by name, the inner one
    winning; the rest by size: under 500 triangles is structure, unless it's a
    component instance."""
    assert layer_of(("SketchUp", "group_0", "x"), SIZES, GROUPS) is Layer.TERRAIN
    assert layer_of(("SketchUp", "group_2", "group_55"), SIZES, GROUPS) is Layer.ROOF
    assert layer_of(("SketchUp", "group_7", "group_55"), SIZES, GROUPS) is Layer.ROOF
    assert layer_of(("SketchUp", "group_7", "x"), SIZES, GROUPS) is Layer.WINDOWS
    assert (
        layer_of(("SketchUp", "group_2", "group_9"), SIZES, GROUPS) is Layer.STRUCTURE
    )
    assert (
        layer_of(("SketchUp", "group_2", "group_8"), SIZES, GROUPS) is Layer.FURNITURE
    )
    assert (
        layer_of(("SketchUp", "group_2", "instance_3"), SIZES, GROUPS)
        is Layer.FURNITURE
    )
