
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions (in meters, treated as mm-scale units here)
    col_length = 0.05       # column length (X direction)
    col_width = 0.35        # column width (Y direction)
    col_height = 0.725      # column height (Z direction)

    horiz_length = 1.175    # horizontal section length (X direction)
    horiz_width = 0.35      # horizontal section width (Y direction)
    horiz_height = 0.025    # horizontal section height (Z direction)

    # Total X span: two columns + horizontal section between them
    # The columns sit at each end of the horizontal section
    total_length = horiz_length + 2 * col_length  # = 1.175 + 0.05 + 0.05 = 1.275

    # We'll build the upside-down table:
    # - Two vertical columns pointing downward (in -Z)
    # - A horizontal top section connecting them at the top

    # Place everything so the top of the table is at Z=0,
    # columns hang down in -Z direction.

    # Horizontal top slab: centered at origin
    # Spans X: -horiz_length/2 to +horiz_length/2
    # Spans Y: -horiz_width/2 to +horiz_width/2
    # Spans Z: -horiz_height to 0

    horiz_slab = (
        cq.Workplane("XY")
        .box(horiz_length, horiz_width, horiz_height, centered=(True, True, False))
        .translate((0, 0, -horiz_height))
    )

    # Left column:
    # Positioned at X = -(horiz_length/2 + col_length/2)
    # Centered in Y
    # Hangs from Z=0 down to Z=-col_height
    left_col_x = -(horiz_length / 2 + col_length / 2)

    left_col = (
        cq.Workplane("XY")
        .box(col_length, col_width, col_height, centered=(True, True, False))
        .translate((left_col_x, 0, -col_height))
    )

    # Right column:
    right_col_x = (horiz_length / 2 + col_length / 2)

    right_col = (
        cq.Workplane("XY")
        .box(col_length, col_width, col_height, centered=(True, True, False))
        .translate((right_col_x, 0, -col_height))
    )

    # Combine all parts
    final_result = (
        horiz_slab
        .union(left_col)
        .union(right_col)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00985066/gpt_generated.stl")