import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        base_length = 1.5
        base_width = 0.75
        base_height = 0.034954
    
        col_length = 0.35911
        col_width = 0.581568
        col_height = 0.699153
    
        margin = 0.055864
    
        # Create the base rectangle (tabletop)
        base = cq.Workplane("XY").rect(base_length, base_width).extrude(base_height)
    
        # Calculate column center positions along X (length direction)
        # Columns placed at each end with margin from edge
        # Column starts at margin from edge, so center is at:
        col_x = base_length / 2 - margin - col_length / 2
        # col_y = 0 (centered along width)
        col_y = 0
    
        # Create left column (extruding downward from Z=0)
        left_col = (
            cq.Workplane("XY")
            .center(-col_x, col_y)
            .rect(col_length, col_width)
            .extrude(-col_height)  # extrude downward
        )
    
        # Create right column
        right_col = (
            cq.Workplane("XY")
            .center(col_x, col_y)
            .rect(col_length, col_width)
            .extrude(-col_height)  # extrude downward
        )
    
        # Combine all parts
        assembly = base.union(left_col).union(right_col)
    
        # Translate so column bases (at Z=-col_height) align with bottom of base (at Z=0)
        # We need to move up by col_height
        assembly = assembly.translate((0, 0, col_height))
    
        return assembly
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00997677/gpt_generated.stl')
