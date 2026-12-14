
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Base dimensions
    length = 1.48234
    width = 0.413495
    height = 0.039009

    # Right cutout dimensions
    right_cutout_length = 0.147465
    right_cutout_width = 0.183609
    right_cutout_offset = 0.115044  # from right edge

    # Left cutout dimensions
    left_cutout_length = 0.320737
    left_cutout_width = 0.187173
    left_cutout_offset = 0.101171  # from left edge

    # Create the base rectangle centered at origin
    # The rectangle spans from -length/2 to +length/2 in X
    # and from -width/2 to +width/2 in Y

    base_x_min = -length / 2
    base_x_max = length / 2
    base_y_min = -width / 2
    base_y_max = width / 2

    # Right cutout: positioned from the right edge
    # The cutout is on the right side (right edge), centered in Y
    # "positioned 0.115044 units from the right edge" means the cutout starts 0.115044 from right
    right_cutout_x_max = base_x_max
    right_cutout_x_min = base_x_max - right_cutout_offset - right_cutout_length
    # Actually, let's interpret: the cutout is inset from the right edge by right_cutout_offset
    # So the cutout occupies x from (base_x_max - right_cutout_offset - right_cutout_length) to (base_x_max - right_cutout_offset)
    # But since it's a cutout on the edge, it likely goes to the edge
    # Let's place it touching the right edge:
    right_cx = base_x_max - right_cutout_offset - right_cutout_length / 2
    right_cy = 0  # centered in Y

    # Left cutout: positioned from the left edge
    left_cx = base_x_min + left_cutout_offset + left_cutout_length / 2
    left_cy = 0  # centered in Y

    # Build the profile using a 2D sketch with cutouts
    # We'll create the base box and subtract the cutouts

    # Create base solid
    base = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # Right cutout - extends from right edge inward
    # Position: center of cutout
    right_cut_cx = base_x_max - right_cutout_offset - right_cutout_length / 2
    right_cut = (
        cq.Workplane("XY")
        .box(right_cutout_length, right_cutout_width, height)
        .translate((right_cut_cx, right_cy, 0))
    )

    # Left cutout - extends from left edge inward
    left_cut_cx = base_x_min + left_cutout_offset + left_cutout_length / 2
    left_cut = (
        cq.Workplane("XY")
        .box(left_cutout_length, left_cutout_width, height)
        .translate((left_cut_cx, left_cy, 0))
    )

    # Subtract cutouts from base
    result = base.cut(right_cut).cut(left_cut)

    # Apply X-axis adjustment and center vertically (translate half height upward)
    x_adjust = 0.008832
    z_adjust = height / 2

    result = result.translate((x_adjust, 0, z_adjust))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00999126/gpt_generated.stl")