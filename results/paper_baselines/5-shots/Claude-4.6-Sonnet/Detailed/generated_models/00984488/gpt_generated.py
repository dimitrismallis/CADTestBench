
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    side = 0.86802
    height = 0.152284
    radius = side / 2  # Semi-circle radius = 0.43401

    # Build the profile as a closed wire using a series of lines and arc
    # Square bottom-left corner at (-side/2, -side/2) centered on origin
    # Square: bottom-left -> bottom-right -> top-right -> top-left
    # Semi-circle on top: from top-right to top-left going upward (bulging up)

    half = side / 2

    result = (
        cq.Workplane("XY")
        .moveTo(-half, -half)           # bottom-left
        .lineTo(half, -half)            # bottom-right
        .lineTo(half, half)             # top-right
        .threePointArc((0, half + radius), (-half, half))  # semi-circle arc over the top
        .lineTo(-half, -half)           # back to bottom-left (close)
        .close()
        .extrude(height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00984488/gpt_generated.stl")