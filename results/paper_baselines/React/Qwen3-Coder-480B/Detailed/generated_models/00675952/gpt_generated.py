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
        base_length = 1.49593
        top_length = 0.910569
        trapezoid_height = 0.382114
        x_shift = 0.026423
        extrude_width = 0.589754
    
        # Calculate trapezoid vertices
        # Bottom left, bottom right, top right, top left
        # Centered at origin, then shifted by x_shift
        y_bottom = -trapezoid_height/2
        y_top = trapezoid_height/2
    
        x_bottom_left = -base_length/2 + x_shift
        x_bottom_right = base_length/2 + x_shift
        x_top_left = -top_length/2 + x_shift
        x_top_right = top_length/2 + x_shift
    
        # Create trapezoid using Sketch API
        sketch = (
            cq.Sketch()
            .segment((x_bottom_left, y_bottom), (x_bottom_right, y_bottom))
            .segment((x_bottom_right, y_bottom), (x_top_right, y_top))
            .segment((x_top_right, y_top), (x_top_left, y_top))
            .segment((x_top_left, y_top), (x_bottom_left, y_bottom))
            .assemble()
        )
    
        # Extrude the trapezoid to create the prism
        result = cq.Workplane("XY").placeSketch(sketch).extrude(extrude_width)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00675952/gpt_generated.stl')
