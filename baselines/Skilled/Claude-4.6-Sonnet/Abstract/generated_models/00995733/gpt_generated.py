
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Vertical section (tall part of L)
    vert_width = 20.0      # width of vertical section
    vert_height = 80.0     # height of vertical section

    # Horizontal section (short foot of L)
    horiz_width = 35.0     # total width of horizontal foot
    horiz_height = 12.0    # height of horizontal foot

    # Extrusion depth
    depth = 15.0

    # Curve sag for the vertical section's outer edge
    sag = 8.0

    # --- Build the L-shaped profile on XY plane ---
    # We'll trace the outline of the L shape:
    #
    #  (0, vert_height)
    #       |  (vert_width, vert_height)
    #       |         |
    #  [curved outer left edge of vertical section]
    #       |         |
    #  (0,0)----------(horiz_width, 0)
    #                 |
    #            (horiz_width, horiz_height)
    #
    # The LEFT outer edge of the vertical section will be straight,
    # the RIGHT inner edge of the vertical section will have a slight curve.

    # Key points:
    p0 = (0, 0)                                  # bottom-left corner
    p1 = (horiz_width, 0)                        # bottom-right of foot
    p2 = (horiz_width, horiz_height)             # top-right of foot
    p3 = (vert_width, horiz_height)              # inner bottom of vertical section
    p4 = (vert_width, vert_height)               # top-right of vertical section (inner)
    p5 = (0, vert_height)                        # top-left of vertical section

    # The right edge of the vertical section (from p3 to p4) will be curved.
    # We use a sagitta arc: midpoint of the arc bulges outward (to the right).
    # Mid-point for the arc on the right side of the vertical section:
    arc_mid_x = vert_width + sag
    arc_mid_y = (horiz_height + vert_height) / 2.0
    arc_mid = (arc_mid_x, arc_mid_y)

    result = (
        cq.Workplane("XY")
        .moveTo(*p0)
        .lineTo(*p1)
        .lineTo(*p2)
        .lineTo(*p3)
        # Curved right edge of vertical section using a sagitta arc
        .threePointArc(arc_mid, p4)
        .lineTo(*p5)
        .close()
        .extrude(depth)
    )

    # Add a small fillet to soften the inner corner where foot meets vertical
    result = (
        result
        .edges("|Z")
        .edges(">X[-2]")
        .fillet(2.5)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00995733/gpt_generated.stl")