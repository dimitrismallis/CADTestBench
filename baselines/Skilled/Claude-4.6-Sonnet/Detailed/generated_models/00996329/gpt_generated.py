
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    width   = 0.333333   # width of each arm of the L
    height  = 0.083333   # thickness of the bracket material
    length  = 0.666667   # length of the long arm (0.75 - height)
    depth   = 0.333333   # extrusion depth (same as width)

    # --- L-shaped profile on XY plane ---
    # The "L" is built from two rectangles:
    #   Vertical arm : width  x (length + height)  starting at x=0
    #   Horizontal arm: (width + length) x height  starting at x=0, y=0
    #
    # Corner of the L is at the origin (bottom-left).
    # We draw the outline as a closed wire using lineTo / close.

    total_height = length + height   # full height of the vertical arm
    total_width  = width + length    # full width of the horizontal arm

    # Trace the L-shape counter-clockwise starting from bottom-left corner
    l_profile = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(total_width, 0)          # bottom edge (full width)
        .lineTo(total_width, height)     # right side of horizontal arm
        .lineTo(width, height)           # step up to inner corner
        .lineTo(width, total_height)     # right side of vertical arm
        .lineTo(0, total_height)         # top of vertical arm
        .close()                         # back to origin
    )

    # --- Extrude the L-profile along Z ---
    bracket = l_profile.extrude(depth)

    return bracket

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00996329/gpt_generated.stl")