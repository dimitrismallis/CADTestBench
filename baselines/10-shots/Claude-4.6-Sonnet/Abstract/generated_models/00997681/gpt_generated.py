
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    length = 120  # long dimension
    width = 40    # short dimension
    height = 10   # extrusion height
    fillet_r = 8  # corner fillet radius

    # Build the 2D profile using a closed wire with two filleted corners
    # on one of the longer edges (the top edge, at y = width/2).
    # Corners to fillet: top-left and top-right.
    #
    # We'll construct the profile manually using lineTo / tangentArcPoint
    # by walking around the rectangle and inserting arcs at the two top corners.

    half_l = length / 2
    half_w = width / 2
    r = fillet_r

    result = (
        cq.Workplane("XY")
        .moveTo(-half_l, -half_w)                        # bottom-left (sharp)
        .lineTo( half_l, -half_w)                        # bottom-right (sharp)
        .lineTo( half_l,  half_w - r)                    # up to start of top-right fillet
        .tangentArcPoint(( half_l - r,  half_w), relative=False)  # top-right fillet
        .lineTo(-half_l + r,  half_w)                    # across top to start of top-left fillet
        .tangentArcPoint((-half_l,  half_w - r), relative=False)  # top-left fillet
        .close()
        .extrude(height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00997681/gpt_generated.stl")