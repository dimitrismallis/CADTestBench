
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_length = 80.0   # longer side (along X)
    rect_width  = 50.0   # shorter side (along Y)
    rect_height = 20.0   # extrusion height (along Z)
    semi_radius = 20.0   # radius of the semi-circular cutout

    # --- Step 1: Create the base rectangular solid ---
    base = cq.Workplane("XY").rect(rect_length, rect_width).extrude(rect_height)

    # --- Step 2: Draw the semi-circle on the top face ---
    # The flat edge of the semi-circle sits on the longer side (along X).
    # We place the semi-circle centered on the +Y edge of the rectangle.
    # The flat edge is at y = +rect_width/2, and the arc curves inward (toward -Y).
    #
    # Profile (in the XY workplane of the top face):
    #   Start at (-semi_radius, rect_width/2)
    #   Arc through (0, rect_width/2 - semi_radius)   ← midpoint of arc
    #   End at   (+semi_radius, rect_width/2)
    #   Close with a straight line back along the flat edge.

    flat_y   =  rect_width / 2.0          # y-coordinate of the flat edge
    arc_mid  = (0.0, flat_y - semi_radius) # midpoint on the arc (innermost point)

    cutout = (
        cq.Workplane("XY")
        .workplane(offset=rect_height)     # work on the top face plane
        .moveTo(-semi_radius, flat_y)      # start of flat edge (left)
        .threePointArc(
            (arc_mid[0], arc_mid[1]),      # midpoint of arc
            (semi_radius, flat_y)          # end of flat edge (right)
        )
        .lineTo(-semi_radius, flat_y)      # close flat edge
        .close()
        .extrude(rect_height, combine=False)  # build the cutter solid
    )

    # --- Step 3: Subtract the semi-circular prism from the base ---
    final_result = base.cut(cutout)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00995759/gpt_generated.stl")