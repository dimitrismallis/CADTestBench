
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Base rectangular block dimensions
    base_length = 100  # X direction
    base_width = 60    # Y direction
    base_height = 20   # Z direction

    # L-shaped block dimensions (on top of base)
    l_height = 40      # Height of the L-shaped extrusion

    # L-shape arms
    l_arm_x = 60       # Length of horizontal arm (X direction)
    l_arm_y = 60       # Full width (Y direction)
    l_arm_thickness = 25  # Thickness of vertical arm (Y direction)

    # Create the base rectangular block
    base = (
        cq.Workplane("XY")
        .box(base_length, base_width, base_height, centered=False)
    )

    # Create the L-shaped block on top of the base
    # The L-shape is aligned with the corner at (0, 0) of the base
    # L-shape defined as a polygon in 2D, then extruded
    # Corner of base is at (0, 0, base_height)
    # L-shape: full height arm along Y, shorter arm extending in X

    l_shape = (
        cq.Workplane("XY")
        .workplane(offset=base_height)  # Start on top of the base
        .moveTo(0, 0)
        .lineTo(l_arm_x, 0)
        .lineTo(l_arm_x, l_arm_thickness)
        .lineTo(l_arm_thickness, l_arm_thickness)
        .lineTo(l_arm_thickness, l_arm_y)
        .lineTo(0, l_arm_y)
        .close()
        .extrude(l_height)
    )

    # Combine base and L-shaped block
    result = base.union(l_shape)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00998012/gpt_generated.stl")