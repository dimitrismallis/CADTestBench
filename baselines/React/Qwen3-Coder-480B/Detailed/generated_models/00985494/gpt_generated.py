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
        bottom_length = 0.495408
        top_length = 0.148743
        trapezoid_height = 0.233091
        extrude_width = 0.744939
    
        # Create trapezoid sketch
        sketch = cq.Sketch()
    
        # Calculate coordinates for the trapezoid vertices
        # Bottom left: (-bottom_length/2, -trapezoid_height/2)
        # Bottom right: (bottom_length/2, -trapezoid_height/2)
        # Top right: (top_length/2, trapezoid_height/2)
        # Top left: (-top_length/2, trapezoid_height/2)
    
        x1_bottom = -bottom_length / 2
        x2_bottom = bottom_length / 2
        x1_top = -top_length / 2
        x2_top = top_length / 2
        y_bottom = -trapezoid_height / 2
        y_top = trapezoid_height / 2
    
        # Create trapezoid by connecting the points
        sketch = sketch.polygon([
            (x1_bottom, y_bottom),
            (x2_bottom, y_bottom),
            (x2_top, y_top),
            (x1_top, y_top)
        ])
    
        # Create the prism by placing the sketch and extruding
        result = cq.Workplane("XY").placeSketch(sketch).extrude(extrude_width)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00985494/gpt_generated.stl')
