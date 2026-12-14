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
        length = 0.375  # Length of rhombus (distance between opposite vertices)
        width = 0.11438  # Width of rhombus (distance between other opposite vertices)
        height = 0.75   # Extrusion height
    
        # Create a sketch for the rhombus
        sketch = cq.Sketch()
    
        # Calculate vertices of the rhombus
        # Place vertices at (±length/2, 0) and (0, ±width/2)
        v1 = (length/2, 0)
        v2 = (0, width/2)
        v3 = (-length/2, 0)
        v4 = (0, -width/2)
    
        # Draw the rhombus by connecting the vertices
        sketch = sketch.polygon([v1, v2, v3, v4])
    
        # Extrude the rhombus to create a 3D solid
        result = cq.Workplane("XY").placeSketch(sketch).extrude(height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00038438/gpt_generated.stl')
