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
        # Define parameters
        rect_length = 40.0  # Length of rectangle
        rect_width = 30.0   # Width of rectangle (shorter side)
        trap_base = rect_width * 2/3  # Base of trapezium = 2/3 of shorter side
        trap_leg = trap_base / 10     # Leg length = 1/10 of base
        trap_angle = 45               # Base angle in degrees
        extrude_height = 2.0          # Small extrusion height
    
        # Calculate trapezium dimensions
        # For 45 degree angle and leg length, horizontal projection = leg * cos(45°)
        dx = trap_leg * math.cos(math.radians(trap_angle))
        dy = trap_leg * math.sin(math.radians(trap_angle))
        trap_top = trap_base - 2 * dx
    
        # Create sketch
        s = cq.Sketch()
    
        # Draw rectangle centered at origin
        s = s.rect(rect_length, rect_width)
    
        # Position trapezium attached to the top edge of rectangle
        # Slightly offset to the right (marginally to the right of center)
        offset_x = rect_length * 0.1  # 10% of rectangle length to the right
    
        # Define trapezium points (attached to top edge of rectangle):
        # Bottom points are on the edge of the rectangle (y = rect_width/2)
        p1 = (-trap_base/2 + offset_x, rect_width/2)  # Bottom left of trapezium
        p2 = (trap_base/2 + offset_x, rect_width/2)   # Bottom right of trapezium
        p3 = (trap_top/2 + offset_x, rect_width/2 + dy)  # Top right of trapezium
        p4 = (-trap_top/2 + offset_x, rect_width/2 + dy)  # Top left of trapezium
    
        # Draw trapezium using segments to ensure it's part of the same sketch
        s = s.segment(p1, p2).segment(p2, p3).segment(p3, p4).segment(p4, p1)
    
        # Extrude the combined sketch
        result = cq.Workplane("XY").placeSketch(s).extrude(extrude_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00670960/gpt_generated.stl')
