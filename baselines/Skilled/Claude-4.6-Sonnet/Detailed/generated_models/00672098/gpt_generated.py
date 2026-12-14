
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base_length = 0.337772   # X dimension
    base_width  = 0.75       # Y dimension
    base_height = 0.021792   # Z extrusion height

    margin = 0.01816         # margin on sides and top

    # The cutout rectangle dimensions:
    # - Centered in X, so it leaves 'margin' on each side (left and right)
    # - Leaves 'margin' on the top (one end in Y), but is open at the bottom
    # This creates a U-shape: open at the bottom, closed on sides and top

    cutout_length = base_length - 2 * margin   # X: leaves margin on left and right
    # The cutout goes from the bottom edge up to (base_width - margin)
    # so it leaves 'margin' at the top
    cutout_width  = base_width - margin         # Y: leaves margin at top, open at bottom

    # Build the U-shaped profile using the Sketch API
    # Start with the full rectangle, then subtract the inner cutout

    # The base rectangle is centered at origin in XY plane
    # X: from -base_length/2 to +base_length/2
    # Y: from -base_width/2  to +base_width/2

    # The cutout rectangle:
    # X: centered, width = cutout_length
    # Y: we want it open at the bottom (-Y side), so shift it downward
    #    cutout spans from -base_width/2 (bottom) to (-base_width/2 + cutout_width)
    #    center of cutout in Y = -base_width/2 + cutout_width/2

    cutout_center_y = -base_width / 2 + cutout_width / 2

    result = (
        cq.Workplane("XY")
        .rect(base_length, base_width)
        .extrude(base_height)
    )

    # Cut the inner rectangle to form the U-shape
    cutout = (
        cq.Workplane("XY")
        .center(0, cutout_center_y)
        .rect(cutout_length, cutout_width)
        .extrude(base_height)
    )

    final_result = result.cut(cutout)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00672098/gpt_generated.stl")