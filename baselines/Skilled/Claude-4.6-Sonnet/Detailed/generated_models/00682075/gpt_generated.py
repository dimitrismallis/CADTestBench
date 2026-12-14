
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    base_length = 0.75
    step_width = 0.5
    step_reduction = 0.25
    extrude_depth = 0.25

    # Step lengths
    l1 = base_length                        # 0.75 - base
    l2 = base_length - step_reduction       # 0.50 - second step
    l3 = base_length - step_reduction * 2   # 0.25 - third step

    # Height of each step
    h = step_width  # 0.5 per step level

    # Build the side profile as a closed wire using lineTo
    # The profile is drawn in the XY plane (X = horizontal/length, Y = vertical/height)
    # We trace the staircase outline starting from origin (0, 0)
    #
    # Profile outline (staircase viewed from the side):
    #
    #         ___
    #        |   |  <- step 3 (l3 wide, h tall)
    #      __|   |
    #     |       |  <- step 2 (l2 wide, h tall)
    #   __|       |
    #  |           |  <- step 1 (l1 wide, h tall)
    #  |___________|
    #
    # Starting at bottom-left corner (0, 0), going clockwise:

    profile = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        # Bottom edge of step 1 (rightward)
        .lineTo(l1, 0)
        # Right edge of step 1 (upward)
        .lineTo(l1, h)
        # Step inward to step 2 (leftward)
        .lineTo(l2, h)
        # Right edge of step 2 (upward)
        .lineTo(l2, h * 2)
        # Step inward to step 3 (leftward)
        .lineTo(l3, h * 2)
        # Right edge of step 3 (upward)
        .lineTo(l3, h * 3)
        # Top edge of step 3 (leftward back to x=0)
        .lineTo(0, h * 3)
        # Left edge back to origin (downward)
        .close()
    )

    # Extrude the profile by 0.25 units along Z
    pedestal = profile.extrude(extrude_depth)

    # Translate the model to the specified position
    # Target: (0.375, -0.25, -0.020659)
    # The model currently spans X: [0, 0.75], Y: [0, 1.5], Z: [0, 0.25]
    # We translate so the center/reference point moves to the target
    tx = 0.375
    ty = -0.25
    tz = -0.020659

    final_result = pedestal.translate((tx, ty, tz))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00682075/gpt_generated.stl")