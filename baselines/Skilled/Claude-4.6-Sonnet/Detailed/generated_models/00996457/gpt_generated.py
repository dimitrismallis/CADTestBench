
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    large_radius = 0.489821
    small_radius = 0.319623
    offset = 0.260308
    height = 0.006808

    # Centers of the two circles
    center1 = (-offset / 2, 0)
    center2 = (offset / 2, 0)

    # Create the outer shape: union of two overlapping large circles
    # We'll use the Sketch API to create the union of two circles
    outer_sketch = (
        cq.Sketch()
        .circle(large_radius, mode="a")           # circle centered at origin
        .push([cq.Location(cq.Vector(offset, 0, 0))])
        .circle(large_radius, mode="a")           # second circle offset along x
        .reset()
    )

    # Create the inner cutout shape: union of two overlapping small circles
    inner_sketch = (
        cq.Sketch()
        .circle(small_radius, mode="a")           # small circle centered at origin
        .push([cq.Location(cq.Vector(offset, 0, 0))])
        .circle(small_radius, mode="a")           # second small circle offset along x
        .reset()
    )

    # Build the outer solid by extruding the outer sketch
    outer_solid = (
        cq.Workplane("XY")
        .placeSketch(outer_sketch)
        .extrude(height)
    )

    # Build the inner cutout solid by extruding the inner sketch
    inner_solid = (
        cq.Workplane("XY")
        .placeSketch(inner_sketch)
        .extrude(height)
    )

    # Subtract the inner solid from the outer solid to create the holes
    result = outer_solid.cut(inner_solid)

    # Translate so that the shape is centered on the x-axis
    # (the two circles were placed at x=0 and x=offset, so center is at x=offset/2)
    result = result.translate((-offset / 2, 0, 0))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00996457/gpt_generated.stl")