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
        # Table dimensions
        table_length = 120   # X direction
        table_width = 60     # Y direction
        table_thickness = 8  # Z direction (thickness of tabletop)
    
        # Leg dimensions
        leg_length = table_length / 3   # 40mm - 1/3 of table length
        leg_width = table_width          # same as table width (extruded same amount)
        leg_height = 60                  # height of legs (going downward)
    
        # Create the table top
        # Centered at origin, so it spans from -60 to 60 in X, -30 to 30 in Y, 0 to 8 in Z
        table_top = (
            cq.Workplane("XY")
            .box(table_length, table_width, table_thickness, centered=(True, True, False))
        )
    
        # Left leg: connected to the left side of the table
        # Left side is at x = -table_length/2 = -60
        # Leg spans from x = -60 to x = -60 + leg_length = -20
        # Leg goes downward from z=0 to z=-leg_height
        left_leg = (
            cq.Workplane("XY")
            .box(leg_length, leg_width, leg_height, centered=(True, True, False))
            .translate((-table_length/2 + leg_length/2, 0, -leg_height))
        )
    
        # Right leg: connected to the right side of the table
        # Right side is at x = table_length/2 = 60
        # Leg spans from x = 60 - leg_length = 20 to x = 60
        # Leg goes downward from z=0 to z=-leg_height
        right_leg = (
            cq.Workplane("XY")
            .box(leg_length, leg_width, leg_height, centered=(True, True, False))
            .translate((table_length/2 - leg_length/2, 0, -leg_height))
        )
    
        # Combine all parts
        result = table_top.union(left_leg).union(right_leg)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_164434/generated_models/00009307/gpt_generated.stl')
