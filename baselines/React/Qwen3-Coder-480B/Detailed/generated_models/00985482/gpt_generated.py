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
        length = 0.75
        width = 0.340821
        height = 0.031444
        left_margin = 0.117823
        right_margin = 0.16366
        offset = 0.047166
    
        # Create the outer trapezoid using Sketch API
        outer_trapezoid = cq.Sketch().polygon([
            (0, -width/2),           # Bottom left
            (length, -width/2),      # Bottom right
            (length - right_margin, width/2),  # Top right
            (left_margin, width/2)   # Top left
        ])
    
        # Create the inner trapezoid by offsetting the outer one inward
        # First create the same polygon, then select all edges and offset
        temp_sketch = cq.Sketch().polygon([
            (0, -width/2),           # Bottom left
            (length, -width/2),      # Bottom right
            (length - right_margin, width/2),  # Top right
            (left_margin, width/2)   # Top left
        ])
    
        inner_trapezoid = temp_sketch.reset().edges().offset(-offset)  # Negative offset to shrink inward
    
        # Extrude the outer trapezoid
        outer_solid = cq.Workplane("XY").placeSketch(outer_trapezoid).extrude(height)
    
        # Extrude the inner trapezoid as a cut through all
        inner_solid = cq.Workplane("XY").placeSketch(inner_trapezoid).extrude(height)
    
        # Cut the inner trapezoid from the outer one
        result = outer_solid.cut(inner_solid)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00985482/gpt_generated.stl')
