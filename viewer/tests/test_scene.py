"""Which layer each model group lands in."""

from viewer.core.scene import Layer, layer_of

SIZES = {"group_9": 499, "group_8": 500, "instance_3": 10, "group_55": 9999}


def test_layer_of() -> None:
    """Outside the house → terrain; hand-picked groups by name; the rest by
    size: under 500 triangles is structure, unless it's a component instance."""
    assert layer_of(("SketchUp", "group_0", "x"), SIZES) is Layer.TERRAIN
    assert layer_of(("SketchUp", "group_2", "group_55"), SIZES) is Layer.ROOF
    assert layer_of(("SketchUp", "group_2", "group_9"), SIZES) is Layer.STRUCTURE
    assert layer_of(("SketchUp", "group_2", "group_8"), SIZES) is Layer.FURNITURE
    assert layer_of(("SketchUp", "group_2", "instance_3"), SIZES) is Layer.FURNITURE
