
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

    # Centers of the circles
    center1 = (-offset / 2, 0)
    center2 = (offset / 2, 0)

    # Create the outer shape: union of two overlapping large circles
    outer1 = (
        cq.Workplane("XY")
        .moveTo(center1[0], center1[1])
        .circle(large_radius)
        .extrude(height)
    )

    outer2 = (
        cq.Workplane("XY")
        .moveTo(center2[0], center2[1])
        .circle(large_radius)
        .extrude(height)
    )

    outer_shape = outer1.union(outer2)

    # Create the inner cutout shape: union of two overlapping small circles
    inner1 = (
        cq.Workplane("XY")
        .moveTo(center1[0], center1[1])
        .circle(small_radius)
        .extrude(height)
    )

    inner2 = (
        cq.Workplane("XY")
        .moveTo(center2[0], center2[1])
        .circle(small_radius)
        .extrude(height)
    )

    inner_shape = inner1.union(inner2)

    # Subtract the inner shape from the outer shape to create holes
    result = outer_shape.cut(inner_shape)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00996457/gpt_generated.stl")