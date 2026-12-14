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
        diameter = 0.955953
        radius = diameter / 2  # 0.477977
        width = 0.295686  # extrusion height
    
        base_length = 0.163062
        top_length = 0.163062  # equal to base (degenerate trapezoid = rectangle)
        trap_height = diameter - 0.698688  # 0.955953 - 0.698688 = 0.257265
    
        # The trapezium (rectangle in this case) is cut from the top of the circle
        # Top of circle is at y = radius = 0.477977
        # The trapezoid extends downward from the top by trap_height
        # So it goes from y = radius - trap_height to y = radius
        # Centered at x = 0
    
        trap_bottom_y = radius - trap_height  # 0.477977 - 0.257265 = 0.220712
        trap_center_y = radius - trap_height / 2  # center of the trapezoid
    
        # Create the circle sketch
        circle = cq.Workplane("XY").circle(radius)
    
        # Create the trapezoid (rectangle) to subtract
        # Since base = top = 0.163062, it's a rectangle
        # Width = base_length, Height = trap_height
        # Centered at (0, trap_center_y)
    
        # Use the Sketch API for the combined profile
        # Draw circle, then subtract the rectangle from the top
    
        # Method: create circle wire, then subtract rectangle
        # Using Sketch API
    
        s = (
            cq.Sketch()
            .circle(radius)
            .reset()
            .push([(0, trap_center_y)])
            .rect(base_length, trap_height, mode="s")
        )
    
        result = (
            cq.Workplane("XY")
            .placeSketch(s)
            .extrude(width)
            .translate((0, width / 2, -0.272116))
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00681831/gpt_generated.stl')
