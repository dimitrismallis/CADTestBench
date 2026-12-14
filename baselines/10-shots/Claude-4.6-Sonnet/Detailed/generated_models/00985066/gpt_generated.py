
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions in meters (CadQuery uses mm by default, but we'll use the values as given)
    
    # Horizontal section dimensions
    horiz_length = 1.175  # length (X direction)
    horiz_width = 0.35    # width (Y direction)
    horiz_height = 0.025  # height (Z direction)
    
    # Column dimensions
    col_length = 0.05     # length (X direction)
    col_width = 0.35      # width (Y direction)
    col_height = 0.725    # height (Z direction)
    
    # The horizontal section sits at the top (upside-down table top)
    # The columns hang down from the ends of the horizontal section
    
    # Create the horizontal section (the "table top" which is at the bottom of the inverted table)
    horizontal = (
        cq.Workplane("XY")
        .box(horiz_length, horiz_width, horiz_height, centered=[True, True, False])
    )
    
    # The columns extend upward from the ends of the horizontal section
    # Column positions: at the left and right ends of the horizontal section
    # Column center X positions: -(horiz_length/2 - col_length/2) and +(horiz_length/2 - col_length/2)
    col_x_offset = (horiz_length / 2) - (col_length / 2)
    
    # Left column
    left_column = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(-col_x_offset, 0, horiz_height))
        .box(col_length, col_width, col_height, centered=[True, True, False])
    )
    
    # Right column
    right_column = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(col_x_offset, 0, horiz_height))
        .box(col_length, col_width, col_height, centered=[True, True, False])
    )
    
    # Combine all parts
    result = horizontal.union(left_column).union(right_column)
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00985066/gpt_generated.stl")