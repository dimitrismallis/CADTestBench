import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # All units in mm
    col_length = 50      # X, thickness of columns
    col_width = 350      # Y, width of columns (now same as horizontal section)
    col_height = 725     # Z, height of columns

    horiz_length = 1175  # X, length of horizontal section
    horiz_width = 350    # Y, width of horizontal section (same as columns)
    horiz_height = 25    # Z, thickness of horizontal section

    # The "U" is open along X, with columns at each end, horizontal section on top
    # Center the object at (0,0,0) for symmetry

    # Calculate positions
    # The horizontal section is centered at Y=0, Z=col_height + horiz_height/2
    # The columns are at the ends of the horizontal section, centered in Y, base at Z=0

    # X positions for columns (left and right)
    x_left = - (horiz_length / 2) + (col_length / 2)
    x_right = (horiz_length / 2) - (col_length / 2)
    y_center = 0

    # Horizontal section Z position (top of columns)
    horiz_z = col_height + horiz_height / 2

    # Build left column
    left_col = (
        cq.Workplane("XY")
        .box(col_length, horiz_width, col_height, centered=(True, True, False))
        .translate((x_left, y_center, 0))
    )

    # Build right column
    right_col = (
        cq.Workplane("XY")
        .box(col_length, horiz_width, col_height, centered=(True, True, False))
        .translate((x_right, y_center, 0))
    )

    # Build horizontal section
    horiz = (
        cq.Workplane("XY")
        .box(horiz_length, horiz_width, horiz_height, centered=(True, True, True))
        .translate((0, y_center, horiz_z))
    )

    # Combine all parts
    result = left_col.union(right_col).union(horiz)
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00985066/gpt_generated.stl')