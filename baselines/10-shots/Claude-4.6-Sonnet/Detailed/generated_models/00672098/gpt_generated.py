
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Outer dimensions
    length = 0.337772  # X dimension
    width = 0.75       # Y dimension
    height = 0.021792  # Z dimension (extrusion)

    # Margin on sides and top
    margin = 0.01816

    # Inner cutout dimensions
    # Subtract margin on left and right sides (2 * margin in X)
    inner_length = length - 2 * margin
    # Subtract margin on top only (open at bottom for U shape)
    # The cutout goes from the bottom edge up, leaving margin only on sides and top
    inner_width = width - margin  # open at bottom, margin only at top

    # Create the U-shape as a 2D profile then extrude
    # Outer rectangle centered at origin
    # Inner cutout: same center X, but shifted in Y so it's open at the bottom

    # Outer rect: centered at (0, 0)
    # Inner rect: centered at (0, -margin/2) to be open at bottom
    # Inner rect Y center offset: the cutout starts at the bottom of the outer rect
    # Outer rect Y range: -width/2 to +width/2
    # Inner rect should go from -width/2 (bottom, open) to +width/2 - margin (top)
    # Inner rect height = width - margin
    # Inner rect center Y = (-width/2 + (width/2 - margin)) / 2 = -margin/2

    inner_y_center = -margin / 2.0

    result = (
        cq.Workplane("XY")
        .rect(length, width)
        .workplane()
        .moveTo(0, inner_y_center)
        .rect(inner_length, inner_width)
        .extrude(height, combine=False)
    )

    # Build outer box and subtract inner box to get U shape
    outer = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    inner = (
        cq.Workplane("XY")
        .moveTo(0, inner_y_center)
        .rect(inner_length, inner_width)
        .extrude(height)
    )

    u_shape = outer.cut(inner)

    return u_shape

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00672098/gpt_generated.stl")