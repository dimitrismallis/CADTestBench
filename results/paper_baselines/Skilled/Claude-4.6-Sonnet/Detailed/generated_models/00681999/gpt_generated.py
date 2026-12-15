
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_width  = 0.75   # X dimension of the large rectangle
    rect_height = 0.5    # Y dimension of the large rectangle
    depth       = 0.25   # Z extrusion depth

    cutout_size = 0.25   # square cutout side length

    # The large rectangle is centered at the origin in XY.
    # Its top edge is at y = +rect_height/2 = +0.25
    # Its bottom edge is at y = -rect_height/2 = -0.25
    # Its left edge is at x = -rect_width/2  = -0.375
    # Its right edge is at x = +rect_width/2 = +0.375

    # The square cutout:
    #   - top edge aligns with the top edge of the rectangle → top of cutout at y = +0.25
    #   - extends downward by cutout_size → bottom of cutout at y = +0.25 - 0.25 = 0.0 (center of rect)
    #   - centered horizontally on the rectangle → x from -0.125 to +0.125

    # Cutout center in XY:
    cutout_cx = 0.0
    cutout_cy = rect_height / 2 - cutout_size / 2   # = 0.25 - 0.125 = 0.125

    # Build the profile using the Sketch API for a clean polygon with a rectangular hole
    # We'll use the Fluent API: draw the outer rectangle, then subtract the cutout.

    # Outer rectangle profile (centered at origin)
    outer = (
        cq.Workplane("XY")
        .rect(rect_width, rect_height)
    )

    # Subtract the square cutout by drawing it as a cut profile
    # Use .moveTo to position the cutout center, then draw the square
    result = (
        cq.Workplane("XY")
        # Start outer rectangle wire
        .moveTo(-rect_width / 2, -rect_height / 2)
        .lineTo( rect_width / 2, -rect_height / 2)
        .lineTo( rect_width / 2,  rect_height / 2)
        .lineTo( cutout_cx + cutout_size / 2,  rect_height / 2)
        # Drop down along right side of cutout
        .lineTo( cutout_cx + cutout_size / 2,  cutout_cy - cutout_size / 2)
        # Go left across bottom of cutout
        .lineTo( cutout_cx - cutout_size / 2,  cutout_cy - cutout_size / 2)
        # Go up along left side of cutout
        .lineTo( cutout_cx - cutout_size / 2,  rect_height / 2)
        # Continue along top edge back to start
        .lineTo(-rect_width / 2,  rect_height / 2)
        .close()
        .extrude(depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00681999/gpt_generated.stl")