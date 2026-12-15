
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    side = 40.0       # side length of the square
    radius = 20.0     # radius of the circular cutout (quarter circle from corner)
    height = 10.0     # extrusion height

    # Draw the profile on the XY plane.
    # Square corners: bottom-left (0,0), bottom-right (side,0),
    #                 top-right (side,side), top-left (0,side)
    # The circular cutout is a quarter-circle centered at the top-right corner (side, side)
    # with the given radius, removing that quadrant from the square.
    #
    # The profile wire goes:
    #   Start at bottom-left (0, 0)
    #   → right to bottom-right (side, 0)
    #   → up to arc start (side, side - radius)   [right edge, stopping before the arc]
    #   → arc (quarter circle, center at top-right corner) to (side - radius, side)
    #   → left to top-left (0, side)
    #   → down back to (0, 0)

    profile = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(side, 0)                          # bottom edge →
        .lineTo(side, side - radius)              # right edge ↑ (stop before arc)
        .threePointArc(                           # quarter-circle arc (concave cutout)
            (side - radius * (1 - math.cos(math.radians(45))),
             side - radius * (1 - math.sin(math.radians(45)))),
            (side - radius, side)
        )
        .lineTo(0, side)                          # top edge ←
        .close()                                  # left edge ↓ back to origin
        .extrude(height)
    )

    return profile

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00685823/gpt_generated.stl")