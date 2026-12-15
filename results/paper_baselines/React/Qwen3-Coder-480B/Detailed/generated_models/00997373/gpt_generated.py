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
        # Define dimensions
        length = 1.5
        width = 0.016304
        height = 1.22283
    
        hole_diameter = 0.130435
        hole_spacing = 0.195652
        first_hole_offset = 0.433378
    
        # Create the base rectangular solid
        box = cq.Workplane("XY").box(length, width, height)
    
        # Calculate hole positions along the length (X-axis)
        # First hole is at first_hole_offset from the left edge
        # Since box is centered at origin, left edge is at -length/2
        # So first hole X position is: -length/2 + first_hole_offset
        x_start = -length/2 + first_hole_offset
        hole_positions = [
            (x_start, 0),  # Centered in Y (width)
            (x_start + hole_spacing, 0),
            (x_start + 2 * hole_spacing, 0)
        ]
    
        # Verify positions:
        # x_start = -0.75 + 0.433378 = -0.316622
        # x2 = -0.316622 + 0.195652 = -0.12097
        # x3 = -0.12097 + 0.195652 = 0.074682
    
        # Drill the holes through the entire height
        result = box.faces(">Z").workplane().pushPoints(hole_positions).hole(hole_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00997373/gpt_generated.stl')
