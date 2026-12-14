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
        # Define base dimensions
        height = 20  # Arbitrary base height
        width = 2 * height  # Width is twice height
        depth = height / 4  # Extrusion depth is 1/4 height
    
        # Calculate hole dimensions
        hole_width = (5/12) * width
        hole_height = (7/10) * height
        fillet_radius = hole_width/10
    
        # Calculate hole positions (symmetrical about centerline)
        hole_x_offset = width/4  # Center-to-center distance
    
        # Create hole profile using Sketch API for rounded corners
        hole_sketch = (
            cq.Sketch()
            .rect(hole_width, hole_height)
            .vertices()
            .fillet(fillet_radius)
        )
    
        # Create the cinder block
        block = (
            cq.Workplane("XY")
            # Create main block
            .rect(width, height)
            .extrude(depth)
            # Create workplane on top face for holes
            .faces(">Z").workplane()
            # Place hole sketches at both positions
            .pushPoints([(-hole_x_offset, 0), (hole_x_offset, 0)])
            .placeSketch(hole_sketch)
            # Cut all holes through the block
            .cutThruAll()
        )
    
        return block
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00997878/gpt_generated.stl')
