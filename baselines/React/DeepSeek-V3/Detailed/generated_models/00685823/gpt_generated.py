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
        height = 0.668421
        circle_diameter = 0.2625
        circle_radius = circle_diameter / 2
    
        # Create base rectangle and extrude to make a solid block
        result = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Create workplane on top face and position circle at top-right corner
        circle_x = length/2 - circle_radius
        circle_y = width/2 - circle_radius
    
        # Cut the circle through the entire block
        result = result.faces(">Z").workplane().moveTo(circle_x, circle_y).circle(circle_radius).cutThruAll()
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00685823/gpt_generated.stl')
