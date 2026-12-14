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
        rect_height = 0.2727275
        rect_length = 0.477273
        tri_base = 0.204545
        extrude_width = 0.75
    
        # Calculate positions for the pentagon vertices
        # Place the pentagon with its base centered at origin
        half_rect_length = rect_length / 2
        half_tri_base = tri_base / 2
    
        # Define the 5 vertices of the pentagon
        # Starting from bottom left and going clockwise
        vertices = [
            (-half_rect_length, 0),           # Bottom left corner of rectangle
            (half_rect_length, 0),            # Bottom right corner of rectangle
            (half_tri_base, rect_height),     # Right corner of triangle base
            (0, rect_height + 0.15),          # Top of triangle (apex)
            (-half_tri_base, rect_height)     # Left corner of triangle base
        ]
    
        # Create the pentagon using the Sketch API
        sketch = cq.Sketch().polygon(vertices)
    
        # Extrude the sketch to create the prism
        result = cq.Workplane("XY").placeSketch(sketch).extrude(extrude_width)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00670105/gpt_generated.stl')
