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
        # First cylinder: diameter 1.5, height 0.06
        base_cylinder = cq.Workplane("XY").cylinder(0.06, 0.75)
    
        # Second cylinder: diameter 0.75, height 0.375, centered on first
        # It sits on top of the base or starts from the same base?
        # "extrude it to a height of 0.375" - likely starts from z=0
        second_cylinder = cq.Workplane("XY").cylinder(0.375, 0.375)
    
        # Union the two cylinders
        combined = base_cylinder.union(second_cylinder)
    
        # Rectangle cut: length 0.21 (x), width 0.45 (y)
        # Positioned on right side with 0.12 padding from edge of first cylinder
        # First cylinder radius = 0.75
        # Right edge at x = 0.75, padding = 0.12 means rectangle right edge at x = 0.75 - 0.12 = 0.63
        # Rectangle center x = 0.63 - 0.21/2 = 0.525
        # Rectangle center y = 0
    
        rect_x_center = 0.75 - 0.12 - 0.21/2  # = 0.525
        rect_y_center = 0.0
    
        # Create a box to cut - make it tall enough to cut through everything
        cut_box = (
            cq.Workplane("XY")
            .center(rect_x_center, rect_y_center)
            .rect(0.21, 0.45)
            .extrude(1.0)  # tall enough to cut through
        )
    
        # Cut the rectangle from the combined shape
        result = combined.cut(cut_box)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00520671/gpt_generated.stl')
