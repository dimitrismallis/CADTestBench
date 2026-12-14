
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    side = 0.86802
    height = 0.152284
    radius = side / 2  # Semi-circle radius = half the side length

    # Build the profile:
    # Square bottom: corners at (-side/2, 0) to (side/2, side)
    # Semi-circle on top: centered at (0, side), radius = side/2
    
    # We'll draw the closed profile using lineTo and threePointArc
    # Starting from bottom-left corner, going clockwise:
    # Bottom-left: (-side/2, 0)
    # Bottom-right: (side/2, 0)
    # Top-right: (side/2, side)
    # Arc through top: mid-point at (0, side + radius), end at (-side/2, side)
    # Back to bottom-left: (-side/2, 0)

    profile = (
        cq.Workplane("XY")
        .moveTo(-side / 2, 0)
        .lineTo(side / 2, 0)
        .lineTo(side / 2, side)
        .threePointArc((0, side + radius), (-side / 2, side))
        .lineTo(-side / 2, 0)
        .close()
        .extrude(height)
    )

    return profile

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00984488/gpt_generated.stl")