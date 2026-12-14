
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    length = 0.058594
    width  = 0.75
    height = 0.216797

    # Fillet radius on two corners along one long edge
    fillet_r = height - 0.1875  # = 0.029297

    # Build 2D profile on XY, fillet two corners on one long edge, then extrude in +Z
    # Use centered=False so the rectangle spans from (0,0) to (length,width)
    base_2d = (
        cq.Workplane("XY")
        .rect(length, width, centered=False)
    )

    # Fillet the two corners on the long edge at y=width (top edge): (0,width) and (length,width)
    # Select those vertices by bounding box around y=width and all x extremes.
    profile = (
        base_2d
        .vertices(cq.selectors.BoxSelector(
            ( -1e-6, width - 1e-6, -1.0),
            ( length + 1e-6, width + 1e-6,  1.0)
        ))
        .fillet(fillet_r)
    )

    final_result = profile.extrude(height)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00997681/gpt_generated.stl")