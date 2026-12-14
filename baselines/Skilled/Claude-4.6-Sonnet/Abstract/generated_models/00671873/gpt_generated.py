
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Base (bottom step) dimensions
    base_width  = 100.0
    base_height = 20.0

    # Top step dimensions
    top_width   = 60.0
    top_height  = 20.0

    # Depth (extrusion depth)
    depth = 80.0

    # The two rectangles share a common bottom edge at y=0.
    # Base rectangle: centered at x=0, spans from y=0 to y=base_height
    # Top rectangle:  centered at x=0, spans from y=base_height to y=base_height+top_height

    # Build the 2D profile as a closed wire using line segments
    # Vertices (going counter-clockwise from bottom-left):
    #
    #        (-top_width/2, base_height+top_height)
    #              +------------------+
    #              |   top step       |
    #  (-base_width/2, base_height)   (base_width/2, base_height)
    #    +---------+                  +---------+
    #    |              base                    |
    #    +------------------------------------------+
    # (-base_width/2, 0)              (base_width/2, 0)

    bw2 = base_width  / 2.0
    tw2 = top_width   / 2.0
    bh  = base_height
    th  = top_height

    profile = (
        cq.Workplane("XY")
        .moveTo(-bw2, 0)            # bottom-left of base
        .lineTo( bw2, 0)            # bottom-right of base
        .lineTo( bw2, bh)           # top-right of base
        .lineTo( tw2, bh)           # step-in on the right
        .lineTo( tw2, bh + th)      # top-right of top step
        .lineTo(-tw2, bh + th)      # top-left of top step
        .lineTo(-tw2, bh)           # step-in on the left
        .lineTo(-bw2, bh)           # top-left of base
        .close()                    # back to bottom-left
    )

    # Extrude the profile along the Y axis (depth direction)
    pedestal = profile.extrude(depth)

    return pedestal

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00671873/gpt_generated.stl")