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
        # Define parameters for the U-shaped bracket
        u_width = 30.0          # Width of the opening of the U
        u_height = 40.0         # Height of the U
        u_thickness = 5.0       # Thickness of the bracket material
        closing_width = 50.0    # Width of the closing piece (wider than U's width)
        closing_thickness = 5.0 # Thickness of the closing piece
        extrusion_depth = 10.0  # Depth of extrusion
    
        # Create the U-shaped profile using Sketch API
        s = cq.Sketch()
    
        # Left vertical side of U
        left_rect_x = -u_width/2 - u_thickness/2
        left_rect_y = 0
        s = s.push([cq.Location(cq.Vector(left_rect_x, left_rect_y, 0))])
        s = s.rect(u_thickness, u_height, mode='a')
    
        # Right vertical side of U
        right_rect_x = u_width/2 + u_thickness/2
        right_rect_y = 0
        s = s.reset()
        s = s.push([cq.Location(cq.Vector(right_rect_x, right_rect_y, 0))])
        s = s.rect(u_thickness, u_height, mode='a')
    
        # Bottom connecting piece of U (connecting the two vertical sides)
        bottom_rect_x = 0
        bottom_rect_y = -u_height/2 + u_thickness/2
        s = s.reset()
        s = s.push([cq.Location(cq.Vector(bottom_rect_x, bottom_rect_y, 0))])
        s = s.rect(u_width + 2*u_thickness, u_thickness, mode='a')
    
        # Closing piece (wider than the U's opening)
        # Positioned at the open end (top) of the U
        closing_x = 0
        closing_y = u_height/2 - closing_thickness/2
        s = s.reset()
        s = s.push([cq.Location(cq.Vector(closing_x, closing_y, 0))])
        s = s.rect(closing_width, closing_thickness, mode='a')
    
        # Extrude the sketch to create the 3D bracket
        result = cq.Workplane("XY").placeSketch(s).extrude(extrusion_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00034256/gpt_generated.stl')
