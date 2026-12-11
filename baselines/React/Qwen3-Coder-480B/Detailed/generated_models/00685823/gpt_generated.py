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
        length = 0.668421
        width = 0.334211
        circle_diameter = 0.2625
        height = 0.668421
    
        # Create the square base
        base = cq.Workplane("XY").box(length, width, height, centered=False)
    
        # Calculate the position for the circle to be at the top-right corner
        # Since the box is not centered, it goes from (0,0,0) to (length, width, height)
        # We want the circle center to be at (length - radius, width - radius, 0)
        # to have the quadrant removed from the top-right corner
        radius = circle_diameter / 2
        circle_x = length - radius
        circle_y = width - radius
    
        # Create the circular cutout
        result = base.faces(">Z").workplane().center(circle_x, circle_y).circle(radius).cutThruAll()
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00685823/gpt_generated.stl')
