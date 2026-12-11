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
        height = 0.103604
        length = 0.725228
    
        # Calculate intermediate values
        quarter_length = length / 4
        y_offset = quarter_length + 0.0155
        y1 = y_offset
        y2 = length / 2
        y3 = length - y_offset
    
        # Define vertices
        vertices = [
            (0, 0),
            (length, 0),
            (0.932436, y1),
            (1.05676, y2),
            (0.932436, y3),
            (length, length),
            (0, length)
        ]
    
        # Create the sketch
        sketch = cq.Sketch().polygon(vertices)
    
        # Extrude the shape
        result = cq.Workplane("XY").placeSketch(sketch).extrude(height)
    
        # Apply translation and rotation if needed
        # Since no specific translation or rotation was requested, 
        # I'll leave the object at the origin with default orientation
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00039777/gpt_generated.stl')
