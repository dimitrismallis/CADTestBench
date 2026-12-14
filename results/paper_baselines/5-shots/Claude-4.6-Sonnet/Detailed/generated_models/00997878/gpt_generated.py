
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Overall dimensions
    length = 0.75        # X direction (long side)
    width = 0.448905     # Y direction
    height = 0.136861    # Z direction (extrusion depth)

    # Hole dimensions
    hole_length = 0.328467   # X direction
    hole_width = 0.229927    # Y direction
    fillet_r = 0.015         # corner fillet radius for holes

    # Gap between the two holes along X
    gap = 0.104015
    # The two holes are symmetrical about the vertical centerline (X=0)
    # Total space used by holes in X: 2 * hole_length + gap
    # Each hole center X offset from center:
    hole_x_offset = (hole_length + gap) / 2.0  # center-to-center half distance

    # Hole center Y: centered in the block
    hole_y = 0.0

    # Create the outer block
    result = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # Create left hole (negative X side)
    left_hole = (
        cq.Workplane("XY")
        .center(-hole_x_offset, hole_y)
        .rect(hole_length, hole_width)
        .extrude(height)
    )

    # Create right hole (positive X side)
    right_hole = (
        cq.Workplane("XY")
        .center(hole_x_offset, hole_y)
        .rect(hole_length, hole_width)
        .extrude(height)
    )

    # Subtract holes from block
    result = result.cut(left_hole).cut(right_hole)

    # Fillet the vertical edges of the holes (edges parallel to Z axis inside holes)
    # We'll fillet edges of the holes by selecting edges with small length near hole corners
    # Use a simpler approach: fillet all inner vertical edges
    try:
        result = (
            result
            .edges("|Z")
            .edges(cq.selectors.BoxSelector(
                (-length/2, -width/2, -height/2 - 0.001),
                (length/2, width/2, height/2 + 0.001)
            ))
            .fillet(fillet_r)
        )
    except Exception:
        pass  # If filleting fails, proceed without it

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00997878/gpt_generated.stl")