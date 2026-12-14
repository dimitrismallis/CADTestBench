
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    big_radius = 20.0       # radius of the two large overlapping circles
    small_radius = 12.0     # radius of the two small overlapping circles (cutout)
    offset = 15.0           # horizontal offset between circle centers
    height = 10.0           # extrusion height

    # --- Outer shape: union of two overlapping circles ---
    # Circle 1 centered at (-offset/2, 0), Circle 2 centered at (+offset/2, 0)
    cx = offset / 2.0

    circle1 = (
        cq.Workplane("XY")
        .moveTo(-cx, 0)
        .circle(big_radius)
        .extrude(height)
    )

    circle2 = (
        cq.Workplane("XY")
        .moveTo(cx, 0)
        .circle(big_radius)
        .extrude(height)
    )

    outer_shape = circle1.union(circle2)

    # --- Inner cutout: union of two smaller overlapping circles ---
    # Same centers as the outer circles
    cut1 = (
        cq.Workplane("XY")
        .moveTo(-cx, 0)
        .circle(small_radius)
        .extrude(height)
    )

    cut2 = (
        cq.Workplane("XY")
        .moveTo(cx, 0)
        .circle(small_radius)
        .extrude(height)
    )

    inner_cutout = cut1.union(cut2)

    # --- Subtract the inner cutout from the outer shape ---
    result = outer_shape.cut(inner_cutout)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00996457/gpt_generated.stl")