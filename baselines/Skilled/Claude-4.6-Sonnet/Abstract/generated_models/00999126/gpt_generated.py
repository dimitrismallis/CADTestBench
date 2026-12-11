
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    height = 20.0          # base rectangle height
    width  = height * 3    # width is 3x height => 60.0

    # Cutout heights (same for both, centered on left/right edges)
    cutout_h = height / 2  # cutout height = half the rectangle height

    # Left cutout is 3x longer (deeper) than right cutout
    right_cutout_depth = width / 10   # right cutout depth = 6.0
    left_cutout_depth  = right_cutout_depth * 3  # left cutout depth = 18.0

    extrude_depth = 5.0    # small extrusion depth

    # --- Build the 2D profile using line segments ---
    # We'll trace the outline of the rectangle with cutouts
    # Starting from bottom-left corner, going clockwise.
    #
    # Rectangle corners (before cutouts):
    #   BL = (0, 0), BR = (width, 0), TR = (width, height), TL = (0, height)
    #
    # Left cutout: on the left edge (x=0), centered vertically
    #   cutout goes inward (positive x direction)
    #   bottom of cutout: y = (height - cutout_h) / 2
    #   top    of cutout: y = (height + cutout_h) / 2
    #
    # Right cutout: on the right edge (x=width), centered vertically
    #   cutout goes inward (negative x direction)
    #   bottom of cutout: y = (height - cutout_h) / 2
    #   top    of cutout: y = (height + cutout_h) / 2

    lc_y_bot = (height - cutout_h) / 2   # 5.0
    lc_y_top = (height + cutout_h) / 2   # 15.0
    rc_y_bot = lc_y_bot
    rc_y_top = lc_y_top

    # Trace outline clockwise starting from bottom-left (0, 0):
    # Bottom edge: left to right
    # Right edge (with right cutout going inward)
    # Top edge: right to left
    # Left edge (with left cutout going inward)

    profile = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        # Bottom edge
        .hLineTo(width)
        # Right edge bottom segment
        .vLineTo(rc_y_bot)
        # Right cutout: go inward (left), up, back out (right)
        .hLine(-right_cutout_depth)
        .vLine(cutout_h)
        .hLine(right_cutout_depth)
        # Right edge top segment
        .vLineTo(height)
        # Top edge
        .hLineTo(0)
        # Left edge top segment
        .vLineTo(lc_y_top)
        # Left cutout: go inward (right), down, back out (left)
        .hLine(left_cutout_depth)
        .vLine(-cutout_h)
        .hLine(-left_cutout_depth)
        # Left edge bottom segment back to start
        .vLineTo(0)
        .close()
    )

    # Extrude to a small depth
    final_result = profile.extrude(extrude_depth)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00999126/gpt_generated.stl")