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
        # Define trapezoid parameters
        base_width = 50  # Width of the bottom base
        height = 30      # Height of the trapezoid
        base_angle_deg = 70  # Base angle in degrees
        extrude_depth = 5    # Depth for extrusion
    
        # Calculate the base angle in radians
        base_angle_rad = math.radians(base_angle_deg)
    
        # Calculate the top width based on the base angle
        # The horizontal offset from the bottom corner to the top corner
        horizontal_offset = height / math.tan(base_angle_rad)
        top_width = base_width - 2 * horizontal_offset
    
        # Create the trapezoid sketch
        s = cq.Sketch()
    
        # Calculate coordinates for the trapezoid vertices
        # Bottom left vertex
        x1, y1 = -base_width/2, -height/2
        # Bottom right vertex
        x2, y2 = base_width/2, -height/2
        # Top right vertex
        x3, y3 = top_width/2, height/2
        # Top left vertex
        x4, y4 = -top_width/2, height/2
    
        # Draw the trapezoid by connecting the vertices
        s = s.segment((x1, y1), (x2, y2))  # Bottom edge
        s = s.segment((x2, y2), (x3, y3))  # Right edge
        s = s.segment((x3, y3), (x4, y4))  # Top edge
        s = s.segment((x4, y4), (x1, y1))  # Left edge
        s = s.assemble()
    
        # Extrude the sketch
        result = cq.Workplane("XY").placeSketch(s).extrude(extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00999141/gpt_generated.stl')
