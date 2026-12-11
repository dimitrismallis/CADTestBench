
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    # Part 1 (base block)
    L1 = 1.40217
    W1 = 0.062517
    H1 = 0.75

    # Part 2 (middle block, on top of part 1)
    L2 = 1.27174
    W2 = 0.103421
    H2 = 0.75

    # Part 3 (top trapezoid prism, on top of part 2)
    trap_base_w = 1.33696          # bottom width of trapezoid (in X direction)
    trap_top_w = trap_base_w * 0.92  # "slightly smaller than the base"
    trap_h_2d = 0.75               # trapezoid height in 2D profile (in Y direction)
    trap_len = L2                  # extrude length (in Z direction) to match middle block length
    trap_angle_deg = 72.0          # included for intent; geometry is defined by widths/height

    # --- Build Part 1: base rectangular prism ---
    base = cq.Workplane("XY").box(L1, W1, H1, centered=True)

    # --- Build Part 2: second rectangular prism on top of Part 1 ---
    # Placed centered, with its bottom face coincident with the top face of base.
    mid = (
        cq.Workplane("XY")
        .box(L2, W2, H2, centered=True)
        .translate((0, 0, H1 / 2 + H2 / 2))
    )

    # --- Build Part 3: "vertically opposite" isosceles trapezoid on top of Part 2 ---
    # Create trapezoid profile in the XY plane (X=width, Y=height), then extrude along +Z.
    # Then rotate so the extrusion direction becomes +X (so the prism "length" aligns with L2),
    # and place it on top of the mid block.
    #
    # Note: The 72° angle is not strictly required to define an isosceles trapezoid if
    # base/top widths and height are given; we keep it as a parameter for clarity.
    x0 = -trap_base_w / 2
    x1 = trap_base_w / 2
    xt0 = -trap_top_w / 2
    xt1 = trap_top_w / 2
    y0 = 0.0
    y1 = trap_h_2d

    trap_profile = (
        cq.Workplane("XY")
        .moveTo(x0, y0)
        .lineTo(x1, y0)
        .lineTo(xt1, y1)
        .lineTo(xt0, y1)
        .close()
    )

    trap = (
        trap_profile
        .extrude(trap_len, combine=False)                 # extrude along +Z
        .rotate((0, 0, 0), (0, 1, 0), 90)                 # make extrusion along +X
        .translate((0, 0, H1 + H2))                       # sit on top of mid block
        .translate((0, 0, 0))                             # explicit no-op for readability
    )

    # Center the trapezoid along the middle block length (X direction after rotation)
    # After rotation, the prism spans X in [0, trap_len] if created at origin; shift to center it.
    trap = trap.translate((-trap_len / 2, 0, 0))

    # Also center the trapezoid in Y relative to the blocks' width direction.
    # The trapezoid profile uses Y as its "height"; we want that to be vertical (Z).
    # After rotation about Y, the profile's Y remains Y; we need to rotate about X to map Y->Z.
    # Do that and re-place.
    trap = (
        trap
        .rotate((0, 0, 0), (1, 0, 0), -90)                # map profile Y (up) to Z (up)
    )

    # After the extra rotation, re-seat it on top of mid block:
    # Find its current bounding box and shift so its bottom is at Z = H1+H2.
    bb = trap.val().BoundingBox()
    trap = trap.translate((0, 0, (H1 + H2) - bb.zmin))

    # --- Combine all parts ---
    final_result = base.union(mid).union(trap)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00009843/gpt_generated.stl")