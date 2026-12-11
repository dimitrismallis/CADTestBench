
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Outer dimensions (in meters converted to mm for clarity, but we'll use meters directly)
    length = 0.06      # outer length (X)
    width = 0.06       # outer width (Y)
    height = 0.75      # extrusion height (Z)
    padding = 0.0045   # wall thickness (inside padding on all sides)

    # Inner dimensions
    inner_length = length - 2 * padding
    inner_width = width - 2 * padding

    # Create hollow rectangular pipe by extruding outer rectangle with inner cutout
    result = (
        cq.Workplane("XY")
        .rect(length, width)       # outer profile
        .rect(inner_length, inner_width)  # inner profile (hole)
        .extrude(height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00670259/gpt_generated.stl")