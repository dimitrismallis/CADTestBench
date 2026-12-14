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
        rect_length = 40   # Length of rectangle (longer side)
        rect_width = 20    # Width of rectangle (shorter side)
        trap_top_width = 20   # Width of trapezoid's top (smaller) side - connects to rectangle
        trap_bottom_width = 40  # Width of trapezoid's bottom (larger) side
        trap_height = 30      # Height of trapezoid
        extrude_depth = 50    # Depth for extrusion
    
        # Create a single composite 2D sketch
        sketch = cq.Sketch()
    
        # Draw the rectangle
        # Position it centered at origin
        rect_points = [
            (-rect_length/2, -rect_width/2),
            (rect_length/2, -rect_width/2),
            (rect_length/2, rect_width/2),
            (-rect_length/2, rect_width/2)
        ]
        sketch = sketch.polygon(rect_points)
    
        # Draw the trapezoid attached to the top edge of the rectangle
        # The trapezoid's smaller side connects to the rectangle's top edge
        trapezoid_points = [
            (-trap_top_width/2, rect_width/2),  # Top left of trapezoid (connects to rectangle)
            (trap_top_width/2, rect_width/2),   # Top right of trapezoid (connects to rectangle)
            (trap_bottom_width/2, rect_width/2 + trap_height),  # Bottom right of trapezoid
            (-trap_bottom_width/2, rect_width/2 + trap_height)  # Bottom left of trapezoid
        ]
        sketch = sketch.polygon(trapezoid_points)
    
        # Extrude the combined sketch
        result = cq.Workplane("XY").placeSketch(sketch).extrude(extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00681760/gpt_generated.stl')
