
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base_length = 0.00875   # X dimension
    base_width  = 0.74801   # Y dimension
    base_height = 0.03125   # Z dimension (extrusion)

    cutout_width  = 0.1625   # Y dimension of cutout
    cutout_height = 0.0125   # Z dimension of cutout
    cutout_offset_from_left = 0.01875  # offset from left edge (Y min side)

    # The cutout length (X) is approximately 1/4 of the base length
    cutout_length = base_length / 4.0  # X dimension of cutout

    # --- Base Object ---
    # Box centered at origin by default
    base = (
        cq.Workplane("XY")
        .box(base_length, base_width, base_height)
    )

    # --- Cutout ---
    # The base box is centered at origin:
    #   X: from -base_length/2 to +base_length/2
    #   Y: from -base_width/2  to +base_width/2
    #   Z: from -base_height/2 to +base_height/2
    #
    # "Bottom right side" => near +Y edge (right), near -Z (bottom)
    # "0.01875 units from the left edge" => left edge is at Y = -base_width/2
    #   so cutout starts at Y = -base_width/2 + cutout_offset_from_left
    #
    # Cutout is positioned at the bottom (Z = -base_height/2) and
    # extends upward by cutout_height.
    #
    # Center of cutout in Y:
    cutout_y_start = -base_width / 2.0 + cutout_offset_from_left
    cutout_y_center = cutout_y_start + cutout_width / 2.0

    # Center of cutout in Z (at the bottom):
    cutout_z_center = -base_height / 2.0 + cutout_height / 2.0

    # Center of cutout in X (centered on the base):
    cutout_x_center = 0.0

    # Create the cutout box and subtract it
    cutout = (
        cq.Workplane("XY")
        .box(cutout_length, cutout_width, cutout_height)
        .translate((cutout_x_center, cutout_y_center, cutout_z_center))
    )

    final_result = base.cut(cutout)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00997068/gpt_generated.stl")