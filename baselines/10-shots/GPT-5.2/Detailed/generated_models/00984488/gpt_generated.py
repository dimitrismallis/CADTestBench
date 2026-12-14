
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    side = 0.86802
    r = side / 2.0
    height = 0.152284

    # Build a 2D profile: square (0..side in X and Y) + semicircle on top
    # Semicircle has diameter = side, with its flat edge coincident with y=side.
    profile = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(side, 0)
        .lineTo(side, side)
        # Arc from (side, side) to (0, side) with center at (side/2, side)
        .threePointArc((r, side + r), (0, side))
        .close()
    )

    final_result = profile.extrude(height)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00984488/gpt_generated.stl")