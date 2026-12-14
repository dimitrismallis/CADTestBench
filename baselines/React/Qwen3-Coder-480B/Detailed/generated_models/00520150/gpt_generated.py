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
        # Define the dimensions
        length = 0.75
        width = 0.75
        height = 0.1875
        thickness = 0.25  # Thickness of the L arms
    
        # Create an L-shaped profile by making two rectangles and combining them
        # First create the vertical part of L (along Y axis)
        vertical_part = cq.Workplane("XY").rect(thickness, width, centered=False)
    
        # Then create the horizontal part of L (along X axis)
        horizontal_part = cq.Workplane("XY").rect(length, thickness, centered=False)
    
        # Combine the two parts to form the L shape
        l_shape = vertical_part.add(horizontal_part)
    
        # Extrude the L-shape to the specified height
        result = l_shape.extrude(height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00520150/gpt_generated.stl')
