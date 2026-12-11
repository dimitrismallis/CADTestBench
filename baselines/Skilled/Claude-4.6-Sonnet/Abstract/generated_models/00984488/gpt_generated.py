
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    side = 40.0       # side length of the square
    depth = 20.0      # extrusion depth

    # The square goes from -side/2 to +side/2 in X, and 0 to side in Y.
    # The semi-circle sits on top of the square, centered at (0, side),
    # with radius = side/2, spanning from 0° to 180°.

    half = side / 2.0
    radius = half  # semi-circle radius equals half the square width

    # Build the closed profile using line segments and an arc:
    #   Start at bottom-left corner (-half, 0)
    #   → bottom-right corner ( half, 0)   [bottom edge]
    #   → top-right corner    ( half, side) [right edge]
    #   → arc over the top    (-half, side) [semi-circle, going through (0, side+radius)]
    #   → back to start       (-half, 0)   [left edge, via close()]

    profile = (
        cq.Workplane("XY")
        .moveTo(-half, 0)
        .lineTo( half, 0)           # bottom edge
        .lineTo( half, side)        # right edge
        .threePointArc(             # semi-circle on top
            (0,    side + radius),  # midpoint of arc (topmost point)
            (-half, side)           # end point of arc
        )
        .close()                    # left edge back to start
        .extrude(depth)
    )

    return profile

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00984488/gpt_generated.stl")