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
        side_length = 0.32592
        extrude_height = 0.023387
    
        # Create the sketch as a polygon
        # Vertices of the irregular rhombus (pentagon):
        # Square base with triangle on top
        vertices = [
            (0, 0),                           # Bottom left of square
            (side_length, 0),                 # Bottom right of square
            (side_length, side_length),       # Top right of square
            (side_length, 2 * side_length),   # Top of triangle
            (0, side_length)                  # Top left of square
        ]
    
        # Create the sketch
        sketch = cq.Sketch().polygon(vertices)
    
        # Create the 3D object by placing the sketch and extruding
        result = cq.Workplane("XY").placeSketch(sketch).extrude(extrude_height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00672359/gpt_generated.stl')
