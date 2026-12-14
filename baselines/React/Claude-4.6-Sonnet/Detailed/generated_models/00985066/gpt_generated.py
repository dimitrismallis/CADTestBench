import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions (in meters, but CadQuery uses mm by default - we'll use meters as units)
        col_length = 0.05      # column dimension along X axis
        col_width = 0.35       # column dimension along Y axis
        col_height = 0.725     # column height along Z axis
    
        horiz_length = 1.175   # horizontal section length along X
        horiz_width = 0.35     # horizontal section width along Y
        horiz_height = 0.025   # horizontal section height along Z
    
        # Build the U-shape (upside-down table):
        # Horizontal section at the bottom (z = 0 to horiz_height)
        # Two columns on top at each end (z = horiz_height to horiz_height + col_height)
    
        # Horizontal section - centered at origin in XY, bottom at z=0
        horizontal = (
            cq.Workplane("XY")
            .box(horiz_length, horiz_width, horiz_height, centered=(True, True, False))
        )
    
        # Left column - positioned at left end of horizontal section
        # Left column center X = -(horiz_length/2 - col_length/2)
        left_col_x = -(horiz_length / 2 - col_length / 2)
        left_column = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(left_col_x, 0, horiz_height))
            .box(col_length, col_width, col_height, centered=(True, True, False))
        )
    
        # Right column - positioned at right end of horizontal section
        right_col_x = horiz_length / 2 - col_length / 2
        right_column = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(right_col_x, 0, horiz_height))
            .box(col_length, col_width, col_height, centered=(True, True, False))
        )
    
        # Combine all parts
        result = horizontal.union(left_column).union(right_column)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00985066/gpt_generated.stl')
